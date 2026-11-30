import re

from rapidfuzz import fuzz, process

from app.data import load_categories, load_clubs
from app.schemas import Category, Club

clubs: dict[str, Club] = {}
categories: dict[str, Category] = {}

SEARCH_SCORE_CUTOFF = 70

_TRANSLIT = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",
    "ё": "e",
    "ж": "zh",
    "з": "z",
    "и": "i",
    "й": "y",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "у": "u",
    "ф": "f",
    "х": "h",
    "ц": "ts",
    "ч": "ch",
    "ш": "sh",
    "щ": "sch",
    "ъ": "",
    "ы": "y",
    "ь": "",
    "э": "e",
    "ю": "yu",
    "я": "ya",
}

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _latin(value: str) -> str:
    return "".join(_TRANSLIT.get(char, char) for char in value.lower())


def init(*, seed: bool = True) -> None:
    categories.clear()
    categories.update((category.slug, category) for category in load_categories())

    clubs.clear()
    if seed:
        clubs.update((club.slug, club) for club in load_clubs())


def slugify(value: str) -> str:
    slug = _SLUG_RE.sub("-", _latin(value)).strip("-")
    return slug or "club"


def search_key(value: str) -> str:
    return _SLUG_RE.sub(" ", _latin(value)).strip()


def unique_slug(title: str) -> str:
    base = slugify(title)
    if base not in clubs:
        return base
    suffix = 2
    while f"{base}-{suffix}" in clubs:
        suffix += 1
    return f"{base}-{suffix}"


def normalize(value: str) -> str:
    return " ".join(value.casefold().split())


def search(club_list: list[Club], query: str) -> list[Club]:
    scored: list[tuple[float, Club]] = []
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


def find_duplicate(
    book_title: str, book_authors: str, *, exclude: str | None = None
) -> Club | None:
    key = (normalize(book_title), normalize(book_authors))
    for club in clubs.values():
        if (
            club.slug != exclude
            and (normalize(club.book_title), normalize(club.book_authors)) == key
        ):
            return club
    return None
