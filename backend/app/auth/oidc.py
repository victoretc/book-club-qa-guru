"""Минимальный OIDC-клиент для authentik.

Используется authorization code flow с PKCE. Discovery, обмен кода и JWKS
запрашиваются по внутреннему адресу authentik, а браузерные редиректы строятся
по публичному адресу (см. ``public_url``).
"""

from __future__ import annotations

import secrets
from dataclasses import dataclass
from urllib.parse import urlencode, urlsplit

import httpx
import jwt

from app.config import settings


class OIDCError(Exception):
    """Ошибка обмена кода или проверки токена."""


@dataclass(frozen=True)
class OIDCConfiguration:
    issuer: str
    authorization_endpoint: str
    token_endpoint: str
    jwks_uri: str
    end_session_endpoint: str | None = None


_config_cache: dict[str, OIDCConfiguration] = {}
_jwks_cache: dict[str, dict] = {}


def _discovery_url() -> str:
    return (
        f"{settings.authentik_internal_url.rstrip('/')}"
        f"/application/o/{settings.authentik_app_slug}/.well-known/openid-configuration"
    )


def public_url(url: str) -> str:
    """Заменить origin внутреннего адреса на публичный адрес authentik."""
    public = settings.authentik_url.rstrip("/")
    internal = settings.authentik_internal_url.rstrip("/")
    if public == internal:
        return url

    parsed = urlsplit(url)
    result = f"{public}{parsed.path}"
    if parsed.query:
        result = f"{result}?{parsed.query}"
    return result


def forwarded_headers() -> dict[str, str]:
    """Заголовки reverse proxy, которые ждёт authentik.

    authentik строит `iss` из Host запроса. Backend ходит в него по внутреннему
    адресу (``authentik:9000``), поэтому без этих заголовков в токене окажется
    внутренний issuer, а end-session на публичном адресе его отвергнет.
    """
    public = urlsplit(settings.authentik_url)
    return {
        "Host": public.netloc,
        "X-Forwarded-Host": public.netloc,
        "X-Forwarded-Proto": public.scheme,
    }


async def get_oidc_configuration(*, force: bool = False) -> OIDCConfiguration:
    key = _discovery_url()
    if not force and key in _config_cache:
        return _config_cache[key]

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(key, headers={"Accept": "application/json"})
        response.raise_for_status()
        data = response.json()

    try:
        config = OIDCConfiguration(
            # Discovery запрашивается по внутреннему адресу и строит issuer
            # из Host — возвращаем токенам публичный issuer.
            issuer=public_url(data["issuer"]),
            authorization_endpoint=data["authorization_endpoint"],
            token_endpoint=data["token_endpoint"],
            jwks_uri=data["jwks_uri"],
            end_session_endpoint=data.get("end_session_endpoint"),
        )
    except KeyError as exc:
        raise OIDCError(f"В discovery-документе authentik нет поля {exc}") from exc

    _config_cache[key] = config
    return config


async def build_authorization_url(*, state: str, nonce: str, code_challenge: str) -> str:
    config = await get_oidc_configuration()
    params = {
        "response_type": "code",
        "client_id": settings.authentik_client_id,
        "redirect_uri": settings.auth_redirect_uri,
        "scope": "openid email profile",
        "state": state,
        "nonce": nonce,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }
    endpoint = public_url(config.authorization_endpoint)
    separator = "&" if "?" in endpoint else "?"
    return f"{endpoint}{separator}{urlencode(params)}"


async def exchange_code(*, code: str, code_verifier: str) -> dict:
    config = await get_oidc_configuration()
    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.auth_redirect_uri,
        "client_id": settings.authentik_client_id,
        "client_secret": settings.authentik_client_secret,
        "code_verifier": code_verifier,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            config.token_endpoint,
            data=payload,
            headers={"Accept": "application/json", **forwarded_headers()},
        )

    if response.status_code >= 400:
        raise OIDCError(f"authentik отклонил код авторизации ({response.status_code})")

    data = response.json()
    if not data.get("id_token"):
        raise OIDCError("authentik не вернул id_token")
    return data


async def _get_jwks(*, force: bool = False) -> dict:
    config = await get_oidc_configuration()
    key = config.jwks_uri
    if not force and key in _jwks_cache:
        return _jwks_cache[key]

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(key, headers={"Accept": "application/json"})
        response.raise_for_status()
        data = response.json()

    _jwks_cache[key] = data
    return data


async def validate_id_token(id_token: str, *, nonce: str) -> dict:
    config = await get_oidc_configuration()
    claims: dict = {}

    # Первая попытка идёт по кэшу JWKS, вторая — после принудительного обновления:
    # так ключи подхватываются после ротации.
    for attempt in range(2):
        jwks = await _get_jwks(force=attempt > 0)
        try:
            key_set = jwt.PyJWKSet.from_dict(jwks)
            key_id = jwt.get_unverified_header(id_token).get("kid")
            signing_key = next(
                (key for key in key_set.keys if key.key_id == key_id),
                None,
            )
            if signing_key is None:
                raise jwt.InvalidTokenError(f"Нет ключа {key_id!r} в JWKS")
            claims = jwt.decode(
                id_token,
                signing_key.key,
                algorithms=["RS256", "RS384", "RS512", "ES256", "ES384"],
                audience=settings.authentik_client_id,
                issuer=config.issuer,
                options={"require": ["exp", "iat", "sub", "aud", "iss"]},
            )
            break
        except jwt.PyJWTError as exc:
            if attempt == 0:
                continue
            raise OIDCError("Не удалось проверить id_token") from exc

    if not secrets.compare_digest(str(claims.get("nonce", "")), nonce):
        raise OIDCError("nonce в id_token не совпадает")
    return claims


def clear_cache() -> None:
    """Сбросить кэш discovery/JWKS (нужно в тестах)."""
    _config_cache.clear()
    _jwks_cache.clear()


def id_token_issuer(id_token: str) -> str | None:
    """Issuer из id_token без проверки подписи — нужен для logout-фолбэка."""
    try:
        claims = jwt.decode(
            id_token,
            options={"verify_signature": False, "verify_aud": False, "verify_exp": False},
        )
    except jwt.PyJWTError:
        return None
    issuer = claims.get("iss")
    return str(issuer) if issuer else None
