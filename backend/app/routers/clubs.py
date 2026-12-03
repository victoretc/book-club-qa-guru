from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request, Response, status
from fastapi_pagination import Page, paginate

from app import repository
from app.auth.dependencies import CurrentUser, OptionalCurrentUser
from app.db import SessionDep
from app.schemas import Club, ClubCreate, ClubUpdate

router = APIRouter(prefix="/clubs", tags=["clubs"])


def _not_found(slug: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Клуб {slug!r} не найден")


def _duplicate(exc: repository.DuplicateClubError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"message": "Клуб уже существует", "existing_slug": exc.slug},
    )


def _unknown_categories(exc: repository.UnknownCategoriesError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        detail={"message": "Неизвестные категории", "unknown_categories": exc.slugs},
    )


@router.get("", response_model=Page[Club], summary="Список клубов")
def list_clubs(
    session: SessionDep,
    user: OptionalCurrentUser,
    category: Annotated[str | None, Query(description="Slug категории")] = None,
    q: Annotated[str | None, Query(description="Поиск по названию, книге и авторам")] = None,
    participating: Annotated[
        bool,
        Query(description="Только клубы, в которых участвует текущий пользователь"),
    ] = False,
) -> Page[Club]:
    if participating and user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется авторизация",
        )

    clubs = repository.list_clubs(
        session,
        category=category,
        query=q,
        participating=participating,
        user_id=user.id if user is not None else None,
    )
    return paginate(clubs)


@router.post("", response_model=Club, status_code=status.HTTP_201_CREATED, summary="Создать клуб")
def create_club(
    payload: ClubCreate,
    request: Request,
    response: Response,
    session: SessionDep,
    _user: CurrentUser,
) -> Club:
    try:
        club = repository.create_club(session, payload)
    except repository.UnknownCategoriesError as exc:
        raise _unknown_categories(exc) from None
    except repository.DuplicateClubError as exc:
        raise _duplicate(exc) from None

    response.headers["Location"] = str(request.url_for("get_club", slug=club.slug))
    return club


@router.get("/{slug}", response_model=Club, summary="Получить клуб")
def get_club(slug: str, session: SessionDep, user: OptionalCurrentUser) -> Club:
    try:
        return repository.get_club(session, slug, user_id=user.id if user is not None else None)
    except repository.ClubNotFoundError:
        raise _not_found(slug) from None


@router.post("/{slug}/join", response_model=Club, summary="Присоединиться к клубу")
def join_club(slug: str, session: SessionDep, user: CurrentUser) -> Club:
    try:
        return repository.join_club(session, slug, user)
    except repository.ClubNotFoundError:
        raise _not_found(slug) from None


@router.delete("/{slug}/join", response_model=Club, summary="Покинуть клуб")
def leave_club(slug: str, session: SessionDep, user: CurrentUser) -> Club:
    try:
        return repository.leave_club(session, slug, user)
    except repository.ClubNotFoundError:
        raise _not_found(slug) from None


@router.patch("/{slug}", response_model=Club, summary="Обновить клуб")
def update_club(slug: str, payload: ClubUpdate, session: SessionDep, _user: CurrentUser) -> Club:
    try:
        return repository.update_club(session, slug, payload)
    except repository.ClubNotFoundError:
        raise _not_found(slug) from None
    except repository.UnknownCategoriesError as exc:
        raise _unknown_categories(exc) from None
    except repository.DuplicateClubError as exc:
        raise _duplicate(exc) from None


@router.delete(
    "/{slug}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Удалить клуб",
)
def delete_club(slug: str, session: SessionDep, _user: CurrentUser) -> None:
    try:
        repository.delete_club(session, slug)
    except repository.ClubNotFoundError:
        raise _not_found(slug) from None
