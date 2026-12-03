from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app import repository
from app.auth import tokens
from app.config import settings
from app.db import SessionDep
from app.models import User

bearer_scheme = HTTPBearer(
    auto_error=False,
    description="JWT приложения, полученный после входа через authentik",
)


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Требуется авторизация",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _resolve_user(
    request: Request,
    session: SessionDep,
    credentials: HTTPAuthorizationCredentials | None,
) -> User | None:
    token = (
        credentials.credentials if credentials else request.cookies.get(settings.auth_cookie_name)
    )
    if not token:
        return None

    try:
        payload = tokens.decode_access_token(token)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        return None

    user = repository.get_user(session, user_id)
    if user is None or not user.is_active:
        return None
    return user


def get_current_user(
    request: Request,
    session: SessionDep,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ] = None,
) -> User:
    user = _resolve_user(request, session, credentials)
    if user is None:
        raise _unauthorized() from None
    return user


def get_optional_current_user(
    request: Request,
    session: SessionDep,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ] = None,
) -> User | None:
    return _resolve_user(request, session, credentials)


CurrentUser = Annotated[User, Depends(get_current_user)]
OptionalCurrentUser = Annotated[User | None, Depends(get_optional_current_user)]
