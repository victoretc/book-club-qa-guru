from fastapi import APIRouter

from app import store
from app.schemas import Category

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[Category], summary="Список категорий")
def list_categories() -> list[Category]:
    return sorted(
        store.categories.values(), key=lambda category: (category.position, category.name)
    )
