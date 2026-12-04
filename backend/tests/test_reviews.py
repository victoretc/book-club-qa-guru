import pytest
from fastapi.testclient import TestClient

from app import repository
from app.auth.tokens import create_access_token
from tests.conftest import make_club

REVIEW = {
    "rating": 5,
    "read_pages": 320,
    "text": "Сильная книга, обсуждение в клубе было полезным.",
}


def _create_club(client: TestClient) -> str:
    response = client.post("/api/v1/clubs", json=make_club())
    assert response.status_code == 201
    return response.json()["slug"]


def _join(client: TestClient, slug: str) -> None:
    response = client.post(f"/api/v1/clubs/{slug}/join")
    assert response.status_code == 200


@pytest.fixture
def other_headers(app_factory) -> dict[str, str]:
    _, testing_session = app_factory
    with testing_session() as session:
        user = repository.upsert_user(
            session,
            subject="other-subject",
            email="other@example.com",
            username="other",
            name="Other User",
        )
        return {"Authorization": f"Bearer {create_access_token(user)}"}


def test_list_reviews_is_empty_for_new_club(client: TestClient) -> None:
    slug = "iskusstvo-testirovaniya"

    response = client.get(f"/api/v1/clubs/{slug}/reviews")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 0
    assert body["items"] == []


def test_list_reviews_for_unknown_club_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/clubs/unknown-club/reviews")

    assert response.status_code == 404


def test_create_review_requires_authentication(anonymous_client: TestClient) -> None:
    response = anonymous_client.post(
        "/api/v1/clubs/iskusstvo-testirovaniya/reviews",
        json=REVIEW,
    )

    assert response.status_code == 401


def test_create_review_requires_membership(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)

    response = empty_client.post(f"/api/v1/clubs/{slug}/reviews", json=REVIEW)

    assert response.status_code == 403
    assert response.json()["detail"] == "Оставлять отзывы могут только участники клуба"


def test_create_review(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)
    _join(empty_client, slug)

    response = empty_client.post(f"/api/v1/clubs/{slug}/reviews", json=REVIEW)

    assert response.status_code == 201
    body = response.json()
    assert body["rating"] == 5
    assert body["read_pages"] == 320
    assert body["text"] == REVIEW["text"]
    assert body["reviewer_name"] == "Test User"
    assert body["reviewer_avatar_url"] is None
    assert body["updated_at"] is None

    listed = empty_client.get(f"/api/v1/clubs/{slug}/reviews").json()
    assert listed["total"] == 1
    assert listed["items"][0]["id"] == body["id"]


def test_create_review_twice_returns_conflict(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)
    _join(empty_client, slug)
    empty_client.post(f"/api/v1/clubs/{slug}/reviews", json=REVIEW)

    response = empty_client.post(f"/api/v1/clubs/{slug}/reviews", json=REVIEW)

    assert response.status_code == 409
    assert response.json()["detail"] == "Вы уже оставили отзыв об этом клубе"


def test_create_review_validates_rating(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)
    _join(empty_client, slug)

    response = empty_client.post(
        f"/api/v1/clubs/{slug}/reviews",
        json={**REVIEW, "rating": 6},
    )

    assert response.status_code == 422


def test_create_review_requires_read_pages(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)
    _join(empty_client, slug)

    missing = empty_client.post(
        f"/api/v1/clubs/{slug}/reviews",
        json={"rating": 5, "text": REVIEW["text"]},
    )
    zero = empty_client.post(
        f"/api/v1/clubs/{slug}/reviews",
        json={**REVIEW, "read_pages": 0},
    )

    assert missing.status_code == 422
    assert zero.status_code == 422


def test_create_review_for_unknown_club_returns_404(client: TestClient) -> None:
    response = client.post("/api/v1/clubs/unknown-club/reviews", json=REVIEW)

    assert response.status_code == 404


def test_update_review(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)
    _join(empty_client, slug)
    review = empty_client.post(f"/api/v1/clubs/{slug}/reviews", json=REVIEW).json()

    response = empty_client.patch(
        f"/api/v1/clubs/{slug}/reviews/{review['id']}",
        json={"rating": 4, "text": "Перечитал — впечатление изменилось."},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["rating"] == 4
    assert body["text"] == "Перечитал — впечатление изменилось."
    assert body["read_pages"] == 320
    assert body["updated_at"] is not None


def test_update_review_by_other_user_returns_404(
    empty_client: TestClient,
    other_headers: dict[str, str],
) -> None:
    slug = _create_club(empty_client)
    _join(empty_client, slug)
    review = empty_client.post(f"/api/v1/clubs/{slug}/reviews", json=REVIEW).json()

    response = empty_client.patch(
        f"/api/v1/clubs/{slug}/reviews/{review['id']}",
        json={"rating": 1},
        headers=other_headers,
    )

    assert response.status_code == 404


def test_delete_review(empty_client: TestClient) -> None:
    slug = _create_club(empty_client)
    _join(empty_client, slug)
    review = empty_client.post(f"/api/v1/clubs/{slug}/reviews", json=REVIEW).json()

    response = empty_client.delete(f"/api/v1/clubs/{slug}/reviews/{review['id']}")

    assert response.status_code == 204
    assert empty_client.get(f"/api/v1/clubs/{slug}/reviews").json()["total"] == 0


def test_delete_review_by_other_user_returns_404(
    empty_client: TestClient,
    other_headers: dict[str, str],
) -> None:
    slug = _create_club(empty_client)
    _join(empty_client, slug)
    review = empty_client.post(f"/api/v1/clubs/{slug}/reviews", json=REVIEW).json()

    response = empty_client.delete(
        f"/api/v1/clubs/{slug}/reviews/{review['id']}",
        headers=other_headers,
    )

    assert response.status_code == 404
