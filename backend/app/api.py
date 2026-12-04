from fastapi import APIRouter

from app.routers import auth_router, categories_router, clubs_router, reviews_router

API_PREFIX = "/api/v1"

api_router = APIRouter(prefix=API_PREFIX)
api_router.include_router(auth_router)
api_router.include_router(clubs_router)
api_router.include_router(categories_router)
api_router.include_router(reviews_router)
