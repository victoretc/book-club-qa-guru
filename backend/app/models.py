from datetime import UTC, datetime

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, Text, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}
SQLModel.metadata.naming_convention = NAMING_CONVENTION


class ClubCategory(SQLModel, table=True):
    __tablename__ = "club_categories"

    club_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("clubs.id", ondelete="CASCADE"),
            primary_key=True,
        )
    )
    category_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("categories.id", ondelete="CASCADE"),
            primary_key=True,
            index=True,
        )
    )


class ClubMember(SQLModel, table=True):
    __tablename__ = "club_members"

    club_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("clubs.id", ondelete="CASCADE"),
            primary_key=True,
        )
    )
    user_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("users.id", ondelete="CASCADE"),
            primary_key=True,
            index=True,
        )
    )
    member_name: str = Field(max_length=255, default="")
    joined_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )


class Category(SQLModel, table=True):
    __tablename__ = "categories"

    id: int | None = Field(default=None, primary_key=True)
    slug: str = Field(max_length=100, unique=True, index=True)
    name: str = Field(max_length=200)
    position: int = Field(default=0)

    clubs: list["Club"] = Relationship(
        back_populates="categories",
        link_model=ClubCategory,
    )


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    subject: str = Field(max_length=255, unique=True, index=True)
    email: str = Field(max_length=320, index=True)
    username: str = Field(max_length=150)
    name: str = Field(max_length=255, default="")
    avatar_key: str | None = Field(default=None, max_length=512)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    last_login_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )


class Review(SQLModel, table=True):
    __tablename__ = "reviews"
    __table_args__ = (UniqueConstraint("club_id", "user_id", name="uq_reviews_club_user"),)

    id: int | None = Field(default=None, primary_key=True)
    club_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("clubs.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )
    )
    user_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )
    )
    reviewer_name: str = Field(max_length=255, default="")
    rating: int = Field(ge=1, le=5)
    read_pages: int = Field(ge=1)
    text: str = Field(sa_column=Column(Text, nullable=False))
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    updated_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )


class Club(SQLModel, table=True):
    __tablename__ = "clubs"
    __table_args__ = (UniqueConstraint("book_title_key", "book_authors_key", name="uq_clubs_book"),)

    id: int | None = Field(default=None, primary_key=True)
    slug: str = Field(max_length=200, unique=True, index=True)
    title: str = Field(max_length=200, index=True)
    club_type: str = Field(max_length=50, default="book")
    book_title: str = Field(max_length=200)
    book_authors: str = Field(max_length=300)
    book_title_key: str = Field(max_length=400, index=True)
    book_authors_key: str = Field(max_length=400)
    publication_year: int
    description: str = Field(sa_column=Column(Text, nullable=False))
    telegram_chat_link: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    members_count: int = Field(default=0)
    member_names: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )

    categories: list[Category] = Relationship(
        back_populates="clubs",
        link_model=ClubCategory,
    )
