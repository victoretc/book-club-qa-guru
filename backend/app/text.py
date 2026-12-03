import re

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


def slugify(value: str) -> str:
    slug = _SLUG_RE.sub("-", _latin(value)).strip("-")
    return slug or "club"


def search_key(value: str) -> str:
    return _SLUG_RE.sub(" ", _latin(value)).strip()


def normalize(value: str) -> str:
    return " ".join(value.casefold().split())
