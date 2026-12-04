import re
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Category(BaseModel):
    slug: str
    name: str
    position: int = 0


class User(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    username: str
    name: str
    avatar_url: str | None = None
    is_active: bool
    created_at: datetime
    last_login_at: datetime | None = None


class UserUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    username: Annotated[str | None, Field(min_length=1, max_length=150)] = None
    name: Annotated[str | None, Field(max_length=255)] = None
    email: Annotated[str | None, Field(max_length=320)] = None

    @field_validator("email")
    @classmethod
    def _validate_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not EMAIL_PATTERN.fullmatch(value):
            raise ValueError("Некорректный email")
        return value


class Club(BaseModel):
    slug: str
    title: str
    club_type: str
    categories: list[str]
    book_title: str
    book_authors: str
    publication_year: int
    description: str
    telegram_chat_link: str | None = None
    members_count: int = 0
    member_names: list[str] = Field(default_factory=list)
    is_member: bool = False
    created_at: datetime


class ClubCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: Annotated[str, Field(min_length=1, max_length=200)]
    club_type: Annotated[str, Field(min_length=1, max_length=50)] = "book"
    categories: list[str] = Field(default_factory=list)
    book_title: Annotated[str | None, Field(max_length=200)] = None
    book_authors: Annotated[str, Field(min_length=1, max_length=300)]
    publication_year: Annotated[int, Field(ge=1000, le=2100)]
    description: Annotated[str, Field(min_length=1, max_length=10_000)]
    telegram_chat_link: HttpUrl | None = None

    @field_validator("categories")
    @classmethod
    def _normalize_categories(cls, value: list[str]) -> list[str]:
        slugs = [slug.strip() for slug in value if slug.strip()]
        return list(dict.fromkeys(slugs))


class ClubUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: Annotated[str | None, Field(min_length=1, max_length=200)] = None
    club_type: Annotated[str | None, Field(min_length=1, max_length=50)] = None
    categories: list[str] | None = None
    book_title: Annotated[str | None, Field(max_length=200)] = None
    book_authors: Annotated[str | None, Field(min_length=1, max_length=300)] = None
    publication_year: Annotated[int | None, Field(ge=1000, le=2100)] = None
    description: Annotated[str | None, Field(min_length=1, max_length=10_000)] = None
    telegram_chat_link: HttpUrl | None = None

    @field_validator("categories")
    @classmethod
    def _normalize_categories(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        slugs = [slug.strip() for slug in value if slug.strip()]
        return list(dict.fromkeys(slugs))


class Review(BaseModel):
    id: int
    club_id: int
    user_id: int
    reviewer_name: str
    reviewer_avatar_url: str | None = None
    rating: int
    read_pages: int
    text: str
    created_at: datetime
    updated_at: datetime | None = None


class ReviewCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    rating: Annotated[int, Field(ge=1, le=5)]
    read_pages: Annotated[int, Field(ge=1, le=100_000)]
    text: Annotated[str, Field(min_length=1, max_length=5_000)]


class ReviewUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    rating: Annotated[int | None, Field(ge=1, le=5)] = None
    read_pages: Annotated[int | None, Field(ge=1, le=100_000)] = None
    text: Annotated[str | None, Field(min_length=1, max_length=5_000)] = None
