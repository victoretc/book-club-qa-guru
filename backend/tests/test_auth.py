from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi.testclient import TestClient

from app import repository
from app.auth import oidc
from app.config import settings
from tests.conftest import make_club


@pytest.fixture
def authentik(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_configuration() -> oidc.OIDCConfiguration:
        return oidc.OIDCConfiguration(
            issuer="http://localhost:9000/application/o/book-club-api/",
            authorization_endpoint="http://localhost:9000/application/o/authorize/",
            token_endpoint="http://localhost:9000/application/o/token/",
            jwks_uri="http://localhost:9000/application/o/book-club-api/jwks/",
        )

    monkeypatch.setattr(oidc, "get_oidc_configuration", fake_configuration)


def test_authorize_url_returns_json(
    anonymous_client: TestClient,
    authentik: None,
) -> None:
    response = anonymous_client.get("/api/v1/auth/authorize-url")

    assert response.status_code == 200
    assert response.json()["authorization_url"].startswith(
        "http://localhost:9000/application/o/authorize/?"
    )
    assert "state=" in response.json()["authorization_url"]


def test_login_redirects_to_authentik(
    anonymous_client: TestClient,
    authentik: None,
) -> None:
    response = anonymous_client.get("/api/v1/auth/login", follow_redirects=False)

    assert response.status_code == 307
    location = response.headers["location"]
    assert location.startswith("http://localhost:9000/application/o/authorize/?")
    assert "state=" in location
    assert "code_challenge_method=S256" in location
    assert "session" in response.cookies


def test_email_login_redirects_to_magic_link_flow(
    anonymous_client: TestClient,
    authentik: None,
) -> None:
    response = anonymous_client.get("/api/v1/auth/login/email", follow_redirects=False)

    assert response.status_code == 307
    location = response.headers["location"]
    assert location.startswith("http://localhost:9000/if/flow/book-club-email-login/?next=")
    assert "%2Fapplication%2Fo%2Fauthorize%2F" in location


def test_callback_rejects_unknown_state(anonymous_client: TestClient) -> None:
    response = anonymous_client.get(
        "/api/v1/auth/callback",
        params={"code": "code", "state": "unknown"},
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Некорректный state OIDC"


def test_me_returns_current_user(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["email"] == "tester@example.com"
    assert response.json()["username"] == "tester"


def test_me_requires_auth(anonymous_client: TestClient) -> None:
    assert anonymous_client.get("/api/v1/auth/me").status_code == 401


def test_patch_me_updates_profile(client: TestClient) -> None:
    response = client.patch(
        "/api/v1/auth/me",
        json={"name": "Новое имя", "username": "new-tester", "email": "new@example.com"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Новое имя"
    assert response.json()["username"] == "new-tester"
    assert response.json()["email"] == "new@example.com"
    assert client.get("/api/v1/auth/me").json()["username"] == "new-tester"


def test_patch_me_updates_only_sent_fields(client: TestClient) -> None:
    response = client.patch("/api/v1/auth/me", json={"name": "Только имя"})

    assert response.status_code == 200
    assert response.json()["name"] == "Только имя"
    assert response.json()["username"] == "tester"
    assert response.json()["email"] == "tester@example.com"


def test_patch_me_validates_fields(client: TestClient) -> None:
    assert client.patch("/api/v1/auth/me", json={"email": "не-email"}).status_code == 422
    assert client.patch("/api/v1/auth/me", json={"username": ""}).status_code == 422


def test_patch_me_requires_auth(anonymous_client: TestClient) -> None:
    assert anonymous_client.patch("/api/v1/auth/me", json={"name": "Новое имя"}).status_code == 401


def test_login_again_keeps_edited_profile(client: TestClient, app_factory: tuple[Any, Any]) -> None:
    client.patch("/api/v1/auth/me", json={"name": "Локальное имя", "email": "local@example.com"})

    _, testing_session = app_factory
    with testing_session() as session:
        user = repository.upsert_user(
            session,
            subject="test-subject",
            email="tester@example.com",
            username="tester",
            name="Test User",
        )

    assert user.name == "Локальное имя"
    assert user.email == "local@example.com"


def test_me_rejects_bad_token(anonymous_client: TestClient) -> None:
    response = anonymous_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer definitely-not-a-jwt"},
    )

    assert response.status_code == 401


def test_mutations_require_auth(anonymous_client: TestClient) -> None:
    assert anonymous_client.post("/api/v1/clubs", json=make_club()).status_code == 401
    assert (
        anonymous_client.patch(
            "/api/v1/clubs/iskusstvo-testirovaniya",
            json={"title": "Новое название"},
        ).status_code
        == 401
    )
    assert anonymous_client.delete("/api/v1/clubs/iskusstvo-testirovaniya").status_code == 401


def test_logout_without_id_token_returns_spa_url(client: TestClient) -> None:
    response = client.post("/api/v1/auth/logout")

    assert response.status_code == 200
    assert response.json()["logout_url"] == settings.auth_logout_redirect


def test_logout_without_id_token_redirects_to_spa(client: TestClient) -> None:
    response = client.get("/api/v1/auth/logout", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == settings.auth_logout_redirect


@pytest.fixture
def authentik_with_logout(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_configuration() -> oidc.OIDCConfiguration:
        return oidc.OIDCConfiguration(
            issuer="http://localhost:9000/application/o/book-club-api/",
            authorization_endpoint="http://localhost:9000/application/o/authorize/",
            token_endpoint="http://localhost:9000/application/o/token/",
            jwks_uri="http://localhost:9000/application/o/book-club-api/jwks/",
            end_session_endpoint="http://localhost:9000/application/o/book-club-api/end-session/",
        )

    monkeypatch.setattr(oidc, "get_oidc_configuration", fake_configuration)


def test_logout_sends_state_and_logout_callback(
    client: TestClient,
    authentik_with_logout: None,
) -> None:
    client.cookies.set(settings.auth_id_token_cookie_name, "id-token")

    response = client.get("/api/v1/auth/logout", follow_redirects=False)

    assert response.status_code == 303
    location = response.headers["location"]
    assert location.startswith(
        "http://localhost:9000/application/o/book-club-api/end-session/?"
    )
    query = parse_qs(urlsplit(location).query)
    assert query["id_token_hint"] == ["id-token"]
    assert query["post_logout_redirect_uri"] == [settings.auth_logout_callback_uri]
    assert query["state"][0]

    callback = client.get(
        "/api/v1/auth/logout/callback",
        params={"state": query["state"][0]},
        follow_redirects=False,
    )

    assert callback.status_code == 303
    assert callback.headers["location"] == settings.auth_logout_redirect


def test_logout_callback_rejects_unknown_state(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.get(
        "/api/v1/auth/logout/callback",
        params={"state": "unknown"},
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Некорректный state выхода"
