from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request, Response, status
from fastapi_pagination import Page, paginate

from app import store
from app.schemas import Club, ClubCreate, ClubUpdate

router = APIRouter(prefix="/clubs", tags=["clubs"])

NULLABLE_FIELDS = {"telegram_chat_link"}


def _ensure_categories_known(slugs: list[str]) -> None:
    unknown = [slug for slug in slugs if slug not in store.categories]
    if unknown:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={"message": "Неизвестные категории", "unknown_categories": unknown},
        )


def _ensure_book_is_new(book_title: str, book_authors: str, *, exclude: str | None = None) -> None:
    duplicate = store.find_duplicate(book_title, book_authors, exclude=exclude)
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"message": "Клуб уже существует", "existing_slug": duplicate.slug},
        )


def _get_or_404(slug: str) -> Club:
    club = store.clubs.get(slug)
    if club is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Клуб {slug!r} не найден"
        )
    return club


@router.get("", response_model=Page[Club], summary="Список клубов")
def list_clubs(
    category: Annotated[str | None, Query(description="Slug категории")] = None,
    q: Annotated[str | None, Query(description="Поиск по названию, книге и авторам")] = None,
) -> Page[Club]:
    clubs = list(store.clubs.values())
    if category:
        clubs = [club for club in clubs if category in club.categories]
    if q:
        clubs = store.search(clubs, q)
    return paginate(clubs)


@router.post("", response_model=Club, status_code=status.HTTP_201_CREATED, summary="Создать клуб")
def create_club(payload: ClubCreate, request: Request, response: Response) -> Club:
    _ensure_categories_known(payload.categories)
    _ensure_book_is_new(payload.book_title or payload.title, payload.book_authors)

    club = Club(
        slug=store.unique_slug(payload.title),
        title=payload.title,
        club_type=payload.club_type,
        categories=payload.categories,
        book_title=payload.book_title or payload.title,
        book_authors=payload.book_authors,
        publication_year=payload.publication_year,
        description=payload.description,
        telegram_chat_link=str(payload.telegram_chat_link) if payload.telegram_chat_link else None,
        created_at=datetime.now(UTC),
    )
    store.clubs[club.slug] = club

    response.headers["Location"] = str(request.url_for("get_club", slug=club.slug))
    return club


@router.get("/{slug}", response_model=Club, summary="Получить клуб")
def get_club(slug: str) -> Club:
    return _get_or_404(slug)


@router.patch("/{slug}", response_model=Club, summary="Обновить клуб")
def update_club(slug: str, payload: ClubUpdate) -> Club:
    club = _get_or_404(slug)
    data = payload.model_dump(exclude_unset=True)
    data = {
        field: value
        for field, value in data.items()
        if value is not None or field in NULLABLE_FIELDS
    }

    if "categories" in data:
        _ensure_categories_known(data["categories"])
    if "book_title" in data or "book_authors" in data:
        _ensure_book_is_new(
            data.get("book_title", club.book_title),
            data.get("book_authors", club.book_authors),
            exclude=slug,
        )
    if data.get("telegram_chat_link") is not None:
        data["telegram_chat_link"] = str(data["telegram_chat_link"])

    updated = Club.model_validate({**club.model_dump(), **data})
    store.clubs[slug] = updated
    return updated


@router.delete(
    "/{slug}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Удалить клуб",
)
def delete_club(slug: str) -> None:
    if store.clubs.pop(slug, None) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Клуб {slug!r} не найден"
        )
