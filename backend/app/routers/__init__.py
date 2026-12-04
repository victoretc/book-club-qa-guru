from app.routers.auth import router as auth_router
from app.routers.categories import router as categories_router
from app.routers.clubs import router as clubs_router
from app.routers.reviews import router as reviews_router

__all__ = ["auth_router", "categories_router", "clubs_router", "reviews_router"]
