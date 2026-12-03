import json
from datetime import datetime
from pathlib import Path

from app.schemas import Category, Club

_DATA_DIR = Path(__file__).parent


def load_categories() -> list[Category]:
    raw = json.loads((_DATA_DIR / "categories.json").read_text(encoding="utf-8"))
    return [Category(**item) for item in raw]


def load_clubs() -> list[Club]:
    raw = json.loads((_DATA_DIR / "clubs.json").read_text(encoding="utf-8"))
    return [
        Club(**{**item, "created_at": datetime.fromisoformat(item["created_at"])}) for item in raw
    ]
