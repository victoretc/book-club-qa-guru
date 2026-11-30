from fastapi import APIRouter

from app.routers import categories_router, clubs_router

API_PREFIX = "/api/v1"

api_router = APIRouter(prefix=API_PREFIX)
api_router.include_router(clubs_router)
api_router.include_router(categories_router)
