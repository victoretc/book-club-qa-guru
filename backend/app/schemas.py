from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator


class Category(BaseModel):
    slug: str
    name: str
    position: int = 0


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
    created_at: datetime


class ClubCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: Annotated[str, Field(min_length=1, max_length=200)]
    club_type: Annotated[str, Field(min_length=1, max_length=50)] = "book"
    categories: Annotated[list[str], Field(min_length=1)]
    book_title: Annotated[str | None, Field(max_length=200)] = None
    book_authors: Annotated[str, Field(min_length=1, max_length=300)]
    publication_year: Annotated[int, Field(ge=1000, le=2100)]
    description: Annotated[str, Field(min_length=1, max_length=10_000)]
    telegram_chat_link: HttpUrl | None = None

    @field_validator("categories")
    @classmethod
    def _normalize_categories(cls, value: list[str]) -> list[str]:
        slugs = [slug.strip() for slug in value if slug.strip()]
        if not slugs:
            raise ValueError("Нужна хотя бы одна категория")
        return list(dict.fromkeys(slugs))


class ClubUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: Annotated[str | None, Field(min_length=1, max_length=200)] = None
    club_type: Annotated[str | None, Field(min_length=1, max_length=50)] = None
    categories: Annotated[list[str] | None, Field(min_length=1)] = None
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
        if not slugs:
            raise ValueError("Нужна хотя бы одна категория")
        return list(dict.fromkeys(slugs))
