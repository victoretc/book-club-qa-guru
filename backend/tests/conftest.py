import os
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app import repository
from app.auth.tokens import create_access_token
from app.db import get_session
from app.main import create_app
from app.models import SQLModel, User

TEST_DATABASE_URL = os.getenv(
    "BOOK_CLUB_TEST_DATABASE_URL",
    "postgresql+psycopg://bookclub:bookclub@localhost:5432/bookclub_test",
)


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    test_engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def database(engine: Engine) -> Iterator[None]:
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)


@pytest.fixture
def app_factory(database: None, engine: Engine) -> tuple[Any, sessionmaker]:
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    app = create_app(seed=False)

    def override_session() -> Iterator[Any]:
        with testing_session() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    return app, testing_session


@pytest.fixture
def test_user(app_factory: tuple[Any, sessionmaker]) -> User:
    _, testing_session = app_factory
    with testing_session() as session:
        return repository.upsert_user(
            session,
            subject="test-subject",
            email="tester@example.com",
            username="tester",
            name="Test User",
        )


@pytest.fixture
def auth_headers(test_user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(test_user)}"}


@pytest.fixture
def client(
    app_factory: tuple[Any, sessionmaker],
    auth_headers: dict[str, str],
) -> Iterator[TestClient]:
    app, testing_session = app_factory
    with testing_session() as session:
        repository.seed(session)
    with TestClient(app) as test_client:
        test_client.headers.update(auth_headers)
        yield test_client


@pytest.fixture
def empty_client(
    app_factory: tuple[Any, sessionmaker],
    auth_headers: dict[str, str],
) -> Iterator[TestClient]:
    app, testing_session = app_factory
    with testing_session() as session:
        repository.seed(session, clubs=False)
    with TestClient(app) as test_client:
        test_client.headers.update(auth_headers)
        yield test_client


@pytest.fixture
def anonymous_client(app_factory: tuple[Any, sessionmaker]) -> Iterator[TestClient]:
    app, testing_session = app_factory
    with testing_session() as session:
        repository.seed(session)
    with TestClient(app) as test_client:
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
