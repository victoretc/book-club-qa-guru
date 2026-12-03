"""Собственные JWT приложения, которые выдаются после успешного OIDC-входа."""

from datetime import UTC, datetime, timedelta

import jwt

from app.config import settings
from app.models import User

ALGORITHM = "HS256"


def create_access_token(user: User) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "username": user.username,
        "iat": now,
        "exp": now + timedelta(seconds=settings.auth_token_ttl_seconds),
        "iss": settings.auth_token_issuer,
        "aud": settings.auth_token_audience,
    }
    return jwt.encode(payload, settings.auth_secret, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(
        token,
        settings.auth_secret,
        algorithms=[ALGORITHM],
        audience=settings.auth_token_audience,
        issuer=settings.auth_token_issuer,
        options={"require": ["exp", "iat", "sub"]},
    )
