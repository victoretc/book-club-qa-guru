from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="BOOK_CLUB_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    database_url: str = "postgresql+psycopg://bookclub:bookclub@localhost:5432/bookclub"
    seed_on_startup: bool = True

    # authentik / OIDC
    authentik_url: str = "http://localhost:9000"
    authentik_internal_url: str = "http://localhost:9000"
    authentik_app_slug: str = "book-club-api"
    authentik_client_id: str = "book-club-api"
    authentik_client_secret: str = "book-club-dev-secret"
    authentik_email_flow_slug: str = "book-club-email-login"
    authentik_invalidation_flow_slug: str = "default-invalidation-flow"
    auth_redirect_uri: str = "http://localhost:8000/api/v1/auth/callback"
    auth_success_redirect: str = "/"
    auth_logout_redirect: str = "http://localhost:5173/"
    auth_logout_callback_uri: str = "http://localhost:8000/api/v1/auth/logout/callback"

    # Application session / JWT
    auth_cookie_name: str = "book_club_access_token"
    auth_id_token_cookie_name: str = "book_club_id_token"
    auth_cookie_secure: bool = False
    auth_secret: str = "book-club-dev-jwt-secret-change-me"
    auth_session_secret: str = "book-club-dev-session-secret-change-me"
    auth_token_issuer: str = "book-club-api"
    auth_token_audience: str = "book-club-frontend"
    auth_token_ttl_seconds: int = 12 * 60 * 60
    # Должен быть не меньше времени жизни ссылки из письма (30 минут),
    # иначе state/PKCE истекут раньше, чем пользователь подтвердит email.
    auth_state_ttl_seconds: int = 60 * 60

    # S3 / RustFS. endpoint_url — адрес из контейнера приложения,
    # public_url — адрес, который открывает браузер пользователя.
    s3_endpoint_url: str = "http://localhost:9100"
    s3_public_url: str = "http://localhost:9100"
    s3_access_key: str = "bookclub"
    s3_secret_key: str = "bookclub-secret"
    s3_bucket: str = "book-club-media"
    s3_region: str = "us-east-1"
    avatar_max_source_bytes: int = 5 * 1024 * 1024

    @field_validator("database_url")
    @classmethod
    def _use_psycopg_driver(cls, value: str) -> str:
        for prefix in ("postgres://", "postgresql://"):
            if value.startswith(prefix):
                return "postgresql+psycopg://" + value.removeprefix(prefix)
        return value


settings = Settings()
