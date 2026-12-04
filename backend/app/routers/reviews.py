from fastapi import APIRouter, HTTPException, Response, status
from fastapi_pagination import Page, paginate

from app import repository
from app.auth.dependencies import CurrentUser
from app.db import SessionDep
from app.schemas import Review, ReviewCreate, ReviewUpdate

router = APIRouter(prefix="/clubs/{slug}/reviews", tags=["reviews"])


def _club_not_found(slug: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Клуб {slug!r} не найден")


def _review_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Отзыв не найден")


def _duplicate_review() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Вы уже оставили отзыв об этом клубе",
    )


def _not_a_member() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Оставлять отзывы могут только участники клуба",
    )


@router.get("", response_model=Page[Review], summary="Список отзывов клуба")
def list_reviews(slug: str, session: SessionDep) -> Page[Review]:
    try:
        reviews = repository.list_reviews(session, slug)
    except repository.ClubNotFoundError:
        raise _club_not_found(slug) from None
    return paginate(reviews)


@router.post(
    "",
    response_model=Review,
    status_code=status.HTTP_201_CREATED,
    summary="Оставить отзыв",
)
def create_review(
    slug: str,
    payload: ReviewCreate,
    session: SessionDep,
    user: CurrentUser,
) -> Review:
    try:
        return repository.create_review(session, slug, user, payload)
    except repository.ClubNotFoundError:
        raise _club_not_found(slug) from None
    except repository.NotClubMemberError:
        raise _not_a_member() from None
    except repository.DuplicateReviewError:
        raise _duplicate_review() from None


@router.patch("/{review_id}", response_model=Review, summary="Обновить отзыв")
def update_review(
    slug: str,
    review_id: int,
    payload: ReviewUpdate,
    session: SessionDep,
    user: CurrentUser,
) -> Review:
    try:
        return repository.update_review(session, slug, review_id, user, payload)
    except repository.ClubNotFoundError:
        raise _club_not_found(slug) from None
    except repository.ReviewNotFoundError:
        raise _review_not_found() from None


@router.delete(
    "/{review_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Удалить отзыв",
)
def delete_review(
    slug: str,
    review_id: int,
    session: SessionDep,
    user: CurrentUser,
) -> None:
    try:
        repository.delete_review(session, slug, review_id, user)
    except repository.ClubNotFoundError:
        raise _club_not_found(slug) from None
    except repository.ReviewNotFoundError:
        raise _review_not_found() from None
