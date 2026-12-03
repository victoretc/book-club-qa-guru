from fastapi.testclient import TestClient

from tests.conftest import make_club


def _create_club(client: TestClient) -> str:
    response = client.post("/api/v1/clubs", json=make_club())
    assert response.status_code == 201
    return response.json()["slug"]


def test_join_club_adds_member(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)

    response = empty_client.post(f"/api/v1/clubs/{slug}/join")

    assert response.status_code == 200
    body = response.json()
    assert body["is_member"] is True
    assert body["members_count"] == 1
    assert body["member_names"] == ["Test User"]


def test_join_is_idempotent(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)

    first = empty_client.post(f"/api/v1/clubs/{slug}/join")
    second = empty_client.post(f"/api/v1/clubs/{slug}/join")

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["members_count"] == 1
    assert second.json()["member_names"] == ["Test User"]


def test_leave_club_removes_member(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)
    empty_client.post(f"/api/v1/clubs/{slug}/join")

    response = empty_client.delete(f"/api/v1/clubs/{slug}/join")

    assert response.status_code == 200
    body = response.json()
    assert body["is_member"] is False
    assert body["members_count"] == 0
    assert body["member_names"] == []


def test_leave_without_membership_is_idempotent(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)

    response = empty_client.delete(f"/api/v1/clubs/{slug}/join")

    assert response.status_code == 200
    assert response.json()["is_member"] is False
    assert response.json()["members_count"] == 0


def test_get_club_reports_membership(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)

    before = empty_client.get(f"/api/v1/clubs/{slug}").json()
    empty_client.post(f"/api/v1/clubs/{slug}/join")
    after = empty_client.get(f"/api/v1/clubs/{slug}").json()

    assert before["is_member"] is False
    assert after["is_member"] is True


def test_list_participating_returns_only_joined_clubs(
    empty_client: TestClient,
) -> None:
    joined = _create_club(empty_client)
    empty_client.post(
        "/api/v1/clubs",
        json=make_club(
            title="Другой клуб",
            book_title="Другая книга",
            book_authors="Другой автор",
        ),
    )
    empty_client.post(f"/api/v1/clubs/{joined}/join")

    response = empty_client.get("/api/v1/clubs", params={"participating": "true"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert [club["slug"] for club in body["items"]] == [joined]
    assert body["items"][0]["is_member"] is True


def test_anonymous_list_reports_no_membership(anonymous_client: TestClient) -> None:
    response = anonymous_client.get("/api/v1/clubs")

    assert response.status_code == 200
    assert all(club["is_member"] is False for club in response.json()["items"])


def test_anonymous_cannot_join(anonymous_client: TestClient) -> None:
    response = anonymous_client.post("/api/v1/clubs/iskusstvo-testirovaniya/join")

    assert response.status_code == 401


def test_anonymous_cannot_filter_participating(anonymous_client: TestClient) -> None:
    response = anonymous_client.get("/api/v1/clubs", params={"participating": "true"})

    assert response.status_code == 401


def test_join_unknown_club_returns_404(client: TestClient) -> None:
    response = client.post("/api/v1/clubs/missing/join")

    assert response.status_code == 404


def test_leave_unknown_club_returns_404(client: TestClient) -> None:
    response = client.delete("/api/v1/clubs/missing/join")

    assert response.status_code == 404
