from datetime import UTC, datetime

from rapidfuzz import fuzz, process
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app import models, schemas, storage
from app.data import load_categories, load_clubs
from app.text import normalize, search_key, slugify

SEARCH_SCORE_CUTOFF = 70
NULLABLE_FIELDS = {"telegram_chat_link"}


class UnknownCategoriesError(Exception):
    def __init__(self, slugs: list[str]) -> None:
        self.slugs = slugs


class DuplicateClubError(Exception):
    def __init__(self, slug: str) -> None:
        self.slug = slug


class ClubNotFoundError(Exception):
    def __init__(self, slug: str) -> None:
        self.slug = slug


class NotClubMemberError(Exception):
    def __init__(self, slug: str) -> None:
        self.slug = slug


class DuplicateReviewError(Exception):
    pass


class ReviewNotFoundError(Exception):
    pass


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def get_user(session: Session, user_id: int) -> models.User | None:
    return session.get(models.User, user_id)


def update_user(session: Session, user: models.User, data: dict[str, str]) -> models.User:
    allowed = {"username", "email", "name"}
    for field, value in data.items():
        if field not in allowed:
            continue
        setattr(user, field, value)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def upsert_user(
    session: Session,
    *,
    subject: str,
    email: str,
    username: str,
    name: str,
) -> models.User:
    user = session.scalar(select(models.User).where(models.User.subject == subject))
    now = datetime.now(UTC)
    if user is None:
        user = models.User(
            subject=subject,
            email=email,
            username=username,
            name=name,
            last_login_at=now,
        )
        session.add(user)
    else:
        # Данные из authentik заполняют профиль только при первом входе:
        # дальше пользователь правит их сам, и повторный вход не должен
        # затирать изменения.
        user.last_login_at = now

    session.commit()
    session.refresh(user)
    return user


def _to_schema(club: models.Club, *, is_member: bool = False) -> schemas.Club:
    categories = sorted(club.categories, key=lambda category: (category.position, category.name))
    return schemas.Club(
        slug=club.slug,
        title=club.title,
        club_type=club.club_type,
        categories=[category.slug for category in categories],
        book_title=club.book_title,
        book_authors=club.book_authors,
        publication_year=club.publication_year,
        description=club.description,
        telegram_chat_link=club.telegram_chat_link,
        members_count=club.members_count,
        member_names=list(club.member_names or []),
        is_member=is_member,
        created_at=_as_utc(club.created_at),
    )


def _club_query():
    return select(models.Club).options(selectinload(models.Club.categories))


def _get_model(session: Session, slug: str) -> models.Club:
    club = session.scalar(_club_query().where(models.Club.slug == slug))
    if club is None:
        raise ClubNotFoundError(slug)
    return club


def _resolve_categories(session: Session, slugs: list[str]) -> list[models.Category]:
    unique_slugs = list(dict.fromkeys(slugs))
    found = {
        category.slug: category
        for category in session.scalars(
            select(models.Category).where(models.Category.slug.in_(unique_slugs))
        )
    }
    unknown = [slug for slug in unique_slugs if slug not in found]
    if unknown:
        raise UnknownCategoriesError(unknown)
    return [found[slug] for slug in unique_slugs]


def _ensure_book_is_new(
    session: Session,
    book_title: str,
    book_authors: str,
    *,
    exclude: str | None = None,
) -> None:
    statement = select(models.Club).where(
        models.Club.book_title_key == normalize(book_title),
        models.Club.book_authors_key == normalize(book_authors),
    )
    if exclude is not None:
        statement = statement.where(models.Club.slug != exclude)
    duplicate = session.scalar(statement)
    if duplicate is not None:
        raise DuplicateClubError(duplicate.slug)


def _unique_slug(session: Session, title: str) -> str:
    base = slugify(title)
    existing = set(
        session.scalars(select(models.Club.slug).where(models.Club.slug.like(f"{base}%")))
    )
    if base not in existing:
        return base
    suffix = 2
    while f"{base}-{suffix}" in existing:
        suffix += 1
    return f"{base}-{suffix}"


def search(club_list: list[schemas.Club], query: str) -> list[schemas.Club]:
    scored: list[tuple[float, schemas.Club]] = []
    for club in club_list:
        fields = (club.title, club.book_title, club.book_authors)
        match = process.extractOne(
            query,
            fields,
            scorer=fuzz.partial_ratio,
            processor=search_key,
            score_cutoff=SEARCH_SCORE_CUTOFF,
        )
        if match:
            scored.append((match[1], club))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [club for _, club in scored]


def list_categories(session: Session) -> list[schemas.Category]:
    categories = session.scalars(
        select(models.Category).order_by(models.Category.position, models.Category.name)
    )
    return [
        schemas.Category(slug=category.slug, name=category.name, position=category.position)
        for category in categories
    ]


def _member_club_ids(session: Session, user_id: int) -> set[int]:
    return set(
        session.scalars(
            select(models.ClubMember.club_id).where(models.ClubMember.user_id == user_id)
        )
    )


def list_clubs(
    session: Session,
    *,
    category: str | None = None,
    query: str | None = None,
    participating: bool = False,
    user_id: int | None = None,
) -> list[schemas.Club]:
    statement = _club_query().order_by(models.Club.created_at, models.Club.id)
    if category:
        statement = statement.join(models.Club.categories).where(models.Category.slug == category)
    if participating and user_id is not None:
        statement = statement.join(models.ClubMember).where(models.ClubMember.user_id == user_id)

    member_club_ids = _member_club_ids(session, user_id) if user_id is not None else set()
    clubs = [
        _to_schema(club, is_member=club.id in member_club_ids)
        for club in session.scalars(statement).unique()
    ]
    if query:
        clubs = search(clubs, query)
    return clubs


def get_club(session: Session, slug: str, *, user_id: int | None = None) -> schemas.Club:
    club = _get_model(session, slug)
    is_member = False
    if user_id is not None:
        is_member = session.get(models.ClubMember, (club.id, user_id)) is not None
    return _to_schema(club, is_member=is_member)


def _get_model_for_update(session: Session, slug: str) -> models.Club:
    club = session.scalar(_club_query().where(models.Club.slug == slug).with_for_update())
    if club is None:
        raise ClubNotFoundError(slug)
    return club


def _display_name(user: models.User) -> str:
    name = (user.name or user.username or user.email).strip()
    return name[:255]


def join_club(session: Session, slug: str, user: models.User) -> schemas.Club:
    club = _get_model_for_update(session, slug)
    membership = session.get(models.ClubMember, (club.id, user.id))
    if membership is None:
        member_name = _display_name(user)
        session.add(
            models.ClubMember(
                club_id=club.id,
                user_id=user.id,
                member_name=member_name,
            )
        )
        club.members_count = (club.members_count or 0) + 1
        club.member_names = [*(club.member_names or []), member_name]
        session.commit()

    return _to_schema(club, is_member=True)


def leave_club(session: Session, slug: str, user: models.User) -> schemas.Club:
    club = _get_model_for_update(session, slug)
    membership = session.get(models.ClubMember, (club.id, user.id))
    if membership is not None:
        member_name = membership.member_name
        session.delete(membership)
        club.members_count = max(0, (club.members_count or 0) - 1)
        names = list(club.member_names or [])
        if member_name in names:
            names.remove(member_name)
        club.member_names = names
        session.commit()

    return _to_schema(club, is_member=False)


def create_club(session: Session, payload: schemas.ClubCreate) -> schemas.Club:
    categories = _resolve_categories(session, payload.categories)
    book_title = payload.book_title or payload.title
    _ensure_book_is_new(session, book_title, payload.book_authors)

    club = models.Club(
        slug=_unique_slug(session, payload.title),
        title=payload.title,
        club_type=payload.club_type,
        book_title=book_title,
        book_authors=payload.book_authors,
        book_title_key=normalize(book_title),
        book_authors_key=normalize(payload.book_authors),
        publication_year=payload.publication_year,
        description=payload.description,
        telegram_chat_link=str(payload.telegram_chat_link) if payload.telegram_chat_link else None,
        created_at=datetime.now(UTC),
        categories=categories,
    )
    session.add(club)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        duplicate = session.scalar(
            select(models.Club).where(
                models.Club.book_title_key == normalize(book_title),
                models.Club.book_authors_key == normalize(payload.book_authors),
            )
        )
        if duplicate is not None:
            raise DuplicateClubError(duplicate.slug) from None
        raise

    return _to_schema(club)


def update_club(session: Session, slug: str, payload: schemas.ClubUpdate) -> schemas.Club:
    club = _get_model(session, slug)
    data = payload.model_dump(exclude_unset=True)
    data = {
        field: value
        for field, value in data.items()
        if value is not None or field in NULLABLE_FIELDS
    }

    if "categories" in data:
        club.categories = _resolve_categories(session, data.pop("categories"))
    for field, value in data.items():
        if field == "telegram_chat_link" and value is not None:
            value = str(value)
        setattr(club, field, value)

    if "book_title" in data or "book_authors" in data:
        _ensure_book_is_new(
            session,
            club.book_title,
            club.book_authors,
            exclude=club.slug,
        )
        club.book_title_key = normalize(club.book_title)
        club.book_authors_key = normalize(club.book_authors)

    book_title_key = club.book_title_key
    book_authors_key = club.book_authors_key
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        duplicate = session.scalar(
            select(models.Club).where(
                models.Club.book_title_key == book_title_key,
                models.Club.book_authors_key == book_authors_key,
            )
        )
        raise DuplicateClubError(duplicate.slug if duplicate else slug) from None

    return _to_schema(club)


def delete_club(session: Session, slug: str) -> None:
    club = _get_model(session, slug)
    club.categories.clear()
    session.delete(club)
    session.commit()


def _to_review_schema(
    review: models.Review,
    reviewer_avatar_key: str | None = None,
) -> schemas.Review:
    return schemas.Review(
        id=review.id,
        club_id=review.club_id,
        user_id=review.user_id,
        reviewer_name=review.reviewer_name,
        reviewer_avatar_url=storage.avatar_url(reviewer_avatar_key),
        rating=review.rating,
        read_pages=review.read_pages,
        text=review.text,
        created_at=_as_utc(review.created_at),
        updated_at=_as_utc(review.updated_at) if review.updated_at else None,
    )


def list_reviews(session: Session, slug: str) -> list[schemas.Review]:
    club = _get_model(session, slug)
    rows = session.execute(
        select(models.Review, models.User.avatar_key)
        .join(models.User, models.User.id == models.Review.user_id)
        .where(models.Review.club_id == club.id)
        .order_by(models.Review.created_at.desc(), models.Review.id.desc())
    )
    return [_to_review_schema(review, avatar_key) for review, avatar_key in rows]


def _get_review_for_author(
    session: Session,
    club: models.Club,
    review_id: int,
    user: models.User,
) -> models.Review:
    review = session.get(models.Review, review_id)
    if review is None or review.club_id != club.id or review.user_id != user.id:
        raise ReviewNotFoundError
    return review


def create_review(
    session: Session,
    slug: str,
    user: models.User,
    payload: schemas.ReviewCreate,
) -> schemas.Review:
    club = _get_model(session, slug)
    membership = session.get(models.ClubMember, (club.id, user.id))
    if membership is None:
        raise NotClubMemberError(slug)

    existing = session.scalar(
        select(models.Review).where(
            models.Review.club_id == club.id,
            models.Review.user_id == user.id,
        )
    )
    if existing is not None:
        raise DuplicateReviewError

    review = models.Review(
        club_id=club.id,
        user_id=user.id,
        reviewer_name=_display_name(user),
        rating=payload.rating,
        read_pages=payload.read_pages,
        text=payload.text,
        created_at=datetime.now(UTC),
    )
    session.add(review)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise DuplicateReviewError from None

    session.refresh(review)
    return _to_review_schema(review, user.avatar_key)


def update_review(
    session: Session,
    slug: str,
    review_id: int,
    user: models.User,
    payload: schemas.ReviewUpdate,
) -> schemas.Review:
    club = _get_model(session, slug)
    review = _get_review_for_author(session, club, review_id, user)

    data = payload.model_dump(exclude_unset=True)
    data = {field: value for field, value in data.items() if value is not None}
    if data:
        for field, value in data.items():
            setattr(review, field, value)
        review.updated_at = datetime.now(UTC)

    session.add(review)
    session.commit()
    session.refresh(review)
    return _to_review_schema(review, user.avatar_key)


def delete_review(
    session: Session,
    slug: str,
    review_id: int,
    user: models.User,
) -> None:
    club = _get_model(session, slug)
    review = _get_review_for_author(session, club, review_id, user)
    session.delete(review)
    session.commit()


def seed(session: Session, *, clubs: bool = True) -> None:
    existing_categories = set(session.scalars(select(models.Category.slug)))
    for category in load_categories():
        if category.slug not in existing_categories:
            session.add(models.Category(**category.model_dump()))
    session.flush()

    if not clubs:
        session.commit()
        return

    categories = {category.slug: category for category in session.scalars(select(models.Category))}
    existing_clubs = set(session.scalars(select(models.Club.slug)))
    for club in load_clubs():
        if club.slug in existing_clubs:
            continue
        session.add(
            models.Club(
                slug=club.slug,
                title=club.title,
                club_type=club.club_type,
                book_title=club.book_title,
                book_authors=club.book_authors,
                book_title_key=normalize(club.book_title),
                book_authors_key=normalize(club.book_authors),
                publication_year=club.publication_year,
                description=club.description,
                telegram_chat_link=club.telegram_chat_link,
                members_count=club.members_count,
                member_names=club.member_names,
                created_at=club.created_at,
                categories=[categories[slug] for slug in club.categories if slug in categories],
            )
        )
    session.commit()
