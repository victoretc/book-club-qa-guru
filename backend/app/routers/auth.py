import base64
import hashlib
import secrets
from urllib.parse import quote, urlencode, urlsplit

import httpx
from fastapi import APIRouter, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse

from app import repository
from app.auth import oidc
from app.auth.dependencies import CurrentUser
from app.auth.tokens import create_access_token
from app.config import settings
from app.db import SessionDep
from app.schemas import User, UserUpdate

router = APIRouter(prefix="/auth", tags=["auth"])

OIDC_SESSION_KEY = "oidc"
LOGOUT_STATE_KEY = "oidc_logout_state"


def _pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


async def _authorize_url(request: Request) -> str:
    try:
        state = secrets.token_urlsafe(32)
        nonce = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(64)
        request.session[OIDC_SESSION_KEY] = {
            "state": state,
            "nonce": nonce,
            "code_verifier": verifier,
        }
        return await oidc.build_authorization_url(
            state=state,
            nonce=nonce,
            code_challenge=_pkce_challenge(verifier),
        )
    except (httpx.HTTPError, oidc.OIDCError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Сервис авторизации authentik недоступен",
        ) from exc


@router.get("/authorize-url", summary="Получить URL OIDC-авторизации")
async def authorize_url(request: Request, response: Response) -> dict[str, str]:
    response.headers["Cache-Control"] = "no-store"
    return {"authorization_url": await _authorize_url(request)}


@router.get("/login", summary="Войти через authentik (пароль)")
async def login(request: Request) -> RedirectResponse:
    return RedirectResponse(
        await _authorize_url(request), status_code=status.HTTP_307_TEMPORARY_REDIRECT
    )


@router.get("/login/email", summary="Войти через authentik (ссылка на почту)")
async def login_email(request: Request) -> RedirectResponse:
    authorize_url = await _authorize_url(request)
    parsed = urlsplit(authorize_url)
    relative_authorize = parsed.path
    if parsed.query:
        relative_authorize = f"{relative_authorize}?{parsed.query}"

    flow_url = (
        f"{settings.authentik_url.rstrip('/')}/if/flow/"
        f"{settings.authentik_email_flow_slug}/?next={quote(relative_authorize, safe='')}"
    )
    return RedirectResponse(flow_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@router.get("/callback", summary="Callback OIDC")
async def callback(
    request: Request,
    session: SessionDep,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
) -> RedirectResponse:
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"authentik вернул ошибку: {error}",
        )

    oidc_session = request.session.pop(OIDC_SESSION_KEY, None)
    if (
        not code
        or not state
        or not isinstance(oidc_session, dict)
        or not secrets.compare_digest(state, str(oidc_session.get("state", "")))
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Некорректный state OIDC",
        )

    try:
        token_response = await oidc.exchange_code(
            code=code,
            code_verifier=str(oidc_session["code_verifier"]),
        )
        claims = await oidc.validate_id_token(
            token_response["id_token"],
            nonce=str(oidc_session["nonce"]),
        )
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="В сессии OIDC нет обязательных данных",
        ) from exc
    except oidc.OIDCError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Сервис авторизации authentik недоступен",
        ) from exc

    subject = str(claims["sub"])
    email = str(claims.get("email") or "")
    username = str(claims.get("preferred_username") or email or subject)[:150]
    name = str(claims.get("name") or username)[:255]

    user = repository.upsert_user(
        session,
        subject=subject[:255],
        email=email[:320],
        username=username,
        name=name,
    )

    access_token = create_access_token(user)
    response = RedirectResponse(
        url=settings.auth_success_redirect, status_code=status.HTTP_303_SEE_OTHER
    )
    response.set_cookie(
        key=settings.auth_cookie_name,
        value=access_token,
        max_age=settings.auth_token_ttl_seconds,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite="lax",
        path="/",
    )
    response.set_cookie(
        key=settings.auth_id_token_cookie_name,
        value=token_response["id_token"],
        max_age=settings.auth_token_ttl_seconds,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite="lax",
        path="/",
    )
    return response


@router.get("/me", response_model=User, summary="Текущий пользователь")
def me(user: CurrentUser) -> User:
    return user


@router.patch("/me", response_model=User, summary="Обновить профиль")
def update_me(payload: UserUpdate, user: CurrentUser, session: SessionDep) -> User:
    data = payload.model_dump(exclude_unset=True, exclude_none=True)
    return repository.update_user(session, user, data)


async def _logout_url(request: Request) -> str:
    """RP-initiated logout: завершает сессию authentik и возвращает на SPA."""
    id_token = request.cookies.get(settings.auth_id_token_cookie_name)
    if not id_token:
        # Старая сессия без id_token: хотя бы выходим из приложения.
        return settings.auth_logout_redirect

    try:
        config = await oidc.get_oidc_configuration()
    except (httpx.HTTPError, oidc.OIDCError):
        return settings.auth_logout_redirect

    if not config.end_session_endpoint:
        return settings.auth_logout_redirect

    # OIDC RP-Initiated Logout: state защищает callback от logout-CSRF.
    state = secrets.token_urlsafe(32)
    request.session[LOGOUT_STATE_KEY] = state
    params = {
        "id_token_hint": id_token,
        "post_logout_redirect_uri": settings.auth_logout_callback_uri,
        "state": state,
    }
    endpoint = oidc.public_url(config.end_session_endpoint)
    separator = "&" if "?" in endpoint else "?"
    return f"{endpoint}{separator}{urlencode(params)}"


@router.post("/logout", summary="Выйти (JSON)")
async def logout_json(request: Request, response: Response) -> dict[str, str]:
    request.session.clear()
    response.delete_cookie(settings.auth_cookie_name, path="/")
    response.delete_cookie(settings.auth_id_token_cookie_name, path="/")
    return {"logout_url": await _logout_url(request)}


@router.get("/logout", summary="Выйти и завершить сессию authentik")
async def logout(request: Request) -> RedirectResponse:
    # Сначала очищаем сессию, затем кладём в неё state для логаута.
    request.session.clear()
    logout_url = await _logout_url(request)
    response = RedirectResponse(url=logout_url, status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(settings.auth_cookie_name, path="/")
    response.delete_cookie(settings.auth_id_token_cookie_name, path="/")
    return response


@router.get("/logout/callback", summary="Callback выхода из authentik")
def logout_callback(request: Request, state: str | None = None) -> RedirectResponse:
    expected = request.session.pop(LOGOUT_STATE_KEY, None)
    request.session.clear()
    if (
        not state
        or expected is None
        or not secrets.compare_digest(state, str(expected))
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Некорректный state выхода",
        )

    response = RedirectResponse(
        url=settings.auth_logout_redirect, status_code=status.HTTP_303_SEE_OTHER
    )
    response.delete_cookie(settings.auth_cookie_name, path="/")
    response.delete_cookie(settings.auth_id_token_cookie_name, path="/")
    return response
