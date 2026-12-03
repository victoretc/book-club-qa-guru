from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as test_client:
        yield test_client


@pytest.fixture
def empty_client() -> Iterator[TestClient]:
    with TestClient(create_app(seed=False)) as test_client:
        yield test_client


def make_club(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "title": "Искусство тестирования программ",
        "categories": ["testing"],
        "book_authors": "Гленфорд Майерс",
        "publication_year": 2020,
        "description": "Классика тестирования.",
    }
    payload.update(overrides)
    return payload
