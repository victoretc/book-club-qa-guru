from fastapi import APIRouter

from app import repository
from app.db import SessionDep
from app.schemas import Category

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[Category], summary="Список категорий")
def list_categories(session: SessionDep) -> list[Category]:
    return repository.list_categories(session)
