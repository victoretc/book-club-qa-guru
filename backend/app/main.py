from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi_pagination import add_pagination

from app import store
from app.api import api_router
from app.config import settings

TAGS_METADATA = [
    {"name": "clubs", "description": "Создание, чтение, обновление и удаление клубов."},
    {"name": "categories", "description": "Справочник категорий клубов."},
    {"name": "service", "description": "Служебные эндпоинты."},
]

DESCRIPTION = """"""


def create_app(*, seed: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        store.init(seed=seed)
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
        allow_methods=["*"],
        allow_headers=["*"],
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
