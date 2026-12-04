import base64
import hashlib
import secrets
import time
from contextlib import suppress
from typing import Annotated
from urllib.parse import quote, urlencode, urlsplit

import httpx
from fastapi import APIRouter, File, HTTPException, Request, Response, UploadFile, status
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import SQLAlchemyError

from app import models, repository, storage
from app.auth import oidc
from app.auth.dependencies import CurrentUser
from app.auth.tokens import create_access_token
from app.avatars import (
    AVATAR_ALLOWED_CONTENT_TYPES,
    AvatarTooSmallError,
    InvalidAvatarError,
    normalize_avatar,
)
from app.config import settings
from app.db import SessionDep
from app.schemas import User, UserUpdate

router = APIRouter(prefix="/auth", tags=["auth"])

OIDC_SESSION_KEY = "oidc"
LOGOUT_STATE_KEY = "oidc_logout_state"


def _public_user(user: models.User) -> User:
    payload = User.model_validate(user)
    payload.avatar_url = storage.avatar_url(user.avatar_key)
    return payload


def _pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def _oidc_sessions(request: Request) -> dict[str, dict]:
    """Все начатые OIDC-входы: state -> nonce/PKCE/время создания.

    Одна сессия может держать несколько входов одновременно: регистрация
    ждёт подтверждения email до 30 минут, и за это время пользователь может
    открыть вторую вкладку или ещё раз нажать «Войти». Раньше state хранился
    в одном слоте и перезаписывался, ломая ссылку из письма.
    """
    raw = request.session.get(OIDC_SESSION_KEY)
    if not isinstance(raw, dict):
        return {}
    return {
        state: payload
        for state, payload in raw.items()
        if isinstance(state, str) and isinstance(payload, dict)
    }


def _store_oidc_session(request: Request, state: str, payload: dict) -> None:
    now = time.time()
    sessions = {
        key: value
        for key, value in _oidc_sessions(request).items()
        if now - float(value.get("created_at", 0)) < settings.auth_state_ttl_seconds
    }
    sessions[state] = {**payload, "created_at": now}

    # Держим разумный лимит, чтобы сессионная cookie не росла бесконечно.
    for key in list(sessions)[:-10]:
        del sessions[key]

    request.session[OIDC_SESSION_KEY] = sessions


async def _authorize_url(request: Request) -> str:
    try:
        state = secrets.token_urlsafe(32)
        nonce = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(64)
        _store_oidc_session(
            request,
            state,
            {
                "nonce": nonce,
                "code_verifier": verifier,
            },
        )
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

    sessions = _oidc_sessions(request)
    oidc_session = sessions.pop(state, None) if state else None
    request.session[OIDC_SESSION_KEY] = sessions

    if (
        not code
        or not state
        or oidc_session is None
        or time.time() - float(oidc_session.get("created_at", 0))
        > settings.auth_state_ttl_seconds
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
    # Имя пользователь задаёт сам в профиле: из логина его не подставляем.
    name = str(claims.get("name") or "")[:255]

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
    return _public_user(user)


@router.patch("/me", response_model=User, summary="Обновить профиль")
def update_me(payload: UserUpdate, user: CurrentUser, session: SessionDep) -> User:
    data = payload.model_dump(exclude_unset=True, exclude_none=True)
    return _public_user(repository.update_user(session, user, data))


@router.post("/me/avatar", response_model=User, summary="Загрузить фото профиля")
async def upload_avatar(
    file: Annotated[UploadFile, File(description="JPG, PNG или WebP до 5 МБ")],
    user: CurrentUser,
    session: SessionDep,
) -> User:
    content_type = (file.content_type or "").lower()
    if content_type not in AVATAR_ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Поддерживаются JPG, PNG и WebP",
        )

    limit = settings.avatar_max_source_bytes
    data = await file.read(limit + 1)
    await file.close()

    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Файл пустой",
        )
    if len(data) > limit:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Файл больше {limit // (1024 * 1024)} МБ",
        )

    try:
        normalized = normalize_avatar(data)
    except AvatarTooSmallError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except InvalidAvatarError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    # id у авторизованного пользователя всегда есть, но типизация SQLModel — int | None.
    assert user.id is not None
    try:
        new_key = storage.upload_avatar(user.id, normalized)
    except storage.StorageError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    old_key = user.avatar_key
    user.avatar_key = new_key
    session.add(user)
    try:
        session.commit()
        session.refresh(user)
    except SQLAlchemyError:
        session.rollback()
        with suppress(storage.StorageError):
            storage.delete_avatar(new_key)
        raise

    # Старое фото удаляем после коммита: если S3 недоступен, новый аватар
    # уже сохранён, а мусор в бакете не ломает профиль.
    with suppress(storage.StorageError):
        storage.delete_avatar(old_key)

    return _public_user(user)


@router.delete("/me/avatar", response_model=User, summary="Удалить фото профиля")
def delete_avatar(user: CurrentUser, session: SessionDep) -> User:
    old_key = user.avatar_key
    user.avatar_key = None
    session.add(user)
    session.commit()
    session.refresh(user)

    with suppress(storage.StorageError):
        storage.delete_avatar(old_key)

    return _public_user(user)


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

    # Токены, выданные до настройки публичного Host, имеют внутренний iss:
    # end-session их не примет. Для таких сессий используем invalidation flow.
    if oidc.id_token_issuer(id_token) != config.issuer:
        return (
            f"{settings.authentik_url.rstrip('/')}/if/flow/"
            f"{settings.authentik_invalidation_flow_slug}/"
        )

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
