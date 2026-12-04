from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi_pagination import add_pagination
from fastapi_pagination.utils import disable_installed_extensions_check
from starlette.middleware.sessions import SessionMiddleware

from app import repository
from app.api import api_router
from app.config import settings
from app.db import SessionLocal

# Pagination is applied in memory: fuzzy search has to rank all candidates first.
disable_installed_extensions_check()

TAGS_METADATA = [
    {"name": "auth", "description": "Вход и регистрация через authentik."},
    {"name": "clubs", "description": "Создание, чтение, обновление и удаление клубов."},
    {"name": "reviews", "description": "Отзывы участников о клубах."},
    {"name": "categories", "description": "Справочник категорий клубов."},
    {"name": "service", "description": "Служебные эндпоинты."},
]

DESCRIPTION = """"""


def create_app(*, seed: bool | None = None) -> FastAPI:
    seed_enabled = settings.seed_on_startup if seed is None else seed

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if seed_enabled:
            with SessionLocal() as session:
                repository.seed(session)
        yield

    app = FastAPI(
        title="Book Club QA Guru API",
        summary="Book Club QA Guru API",
        description=DESCRIPTION,
        version="0.1.0",
        openapi_tags=TAGS_METADATA,
        swagger_ui_parameters={"filter": True, "displayRequestDuration": True},
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.auth_session_secret,
        max_age=settings.auth_state_ttl_seconds,
        same_site="lax",
        https_only=settings.auth_cookie_secure,
    )
    app.include_router(api_router)
    add_pagination(app)

    @app.get("/health", tags=["service"], summary="Проверка живучести")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/", include_in_schema=False)
    def root(request: Request) -> RedirectResponse:
        return RedirectResponse(url=request.url_for("swagger_ui_html"))

    return app


app = create_app()
