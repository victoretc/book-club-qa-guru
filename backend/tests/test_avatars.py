from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import storage
from app.avatars import AvatarTooSmallError, InvalidAvatarError, normalize_avatar


def image_bytes(size: tuple[int, int] = (800, 600), fmt: str = "PNG") -> bytes:
    buffer = BytesIO()
    Image.new("RGB", size, (200, 120, 60)).save(buffer, format=fmt)
    return buffer.getvalue()


def test_normalize_avatar_returns_square_webp() -> None:
    result = normalize_avatar(image_bytes((900, 600)))

    with Image.open(BytesIO(result)) as image:
        assert image.format == "WEBP"
        assert image.size == (512, 512)


def test_normalize_avatar_rejects_garbage() -> None:
    with pytest.raises(InvalidAvatarError):
        normalize_avatar(b"not-an-image")


def test_normalize_avatar_rejects_unsupported_format() -> None:
    with pytest.raises(InvalidAvatarError):
        normalize_avatar(image_bytes((300, 300), fmt="GIF"))


def test_normalize_avatar_rejects_tiny_image() -> None:
    with pytest.raises(AvatarTooSmallError):
        normalize_avatar(image_bytes((32, 32)))


def test_upload_avatar_returns_public_url(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        storage,
        "upload_avatar",
        lambda user_id, data: f"avatars/{user_id}/test.webp",
    )
    monkeypatch.setattr(storage, "delete_avatar", lambda key: None)

    response = client.post(
        "/api/v1/auth/me/avatar",
        files={"file": ("avatar.png", image_bytes(), "image/png")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["avatar_url"].endswith("/book-club-media/avatars/1/test.webp")


def test_upload_avatar_rejects_wrong_content_type(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/me/avatar",
        files={"file": ("avatar.txt", b"hello", "text/plain")},
    )

    assert response.status_code == 415


def test_upload_avatar_rejects_oversized_file(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("app.routers.auth.settings.avatar_max_source_bytes", 1024)

    response = client.post(
        "/api/v1/auth/me/avatar",
        files={"file": ("avatar.png", b"x" * 2048, "image/png")},
    )

    assert response.status_code == 413


def test_delete_avatar_clears_key(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        storage,
        "upload_avatar",
        lambda user_id, data: f"avatars/{user_id}/test.webp",
    )
    monkeypatch.setattr(storage, "delete_avatar", lambda key: None)
    client.post(
        "/api/v1/auth/me/avatar",
        files={"file": ("avatar.png", image_bytes(), "image/png")},
    )

    response = client.delete("/api/v1/auth/me/avatar")

    assert response.status_code == 200
    assert response.json()["avatar_url"] is None


def test_reviews_include_reviewer_avatar(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        storage,
        "upload_avatar",
        lambda user_id, data: f"avatars/{user_id}/test.webp",
    )
    client.post(
        "/api/v1/auth/me/avatar",
        files={"file": ("avatar.png", image_bytes(), "image/png")},
    )

    slug = "iskusstvo-testirovaniya"
    client.post(f"/api/v1/clubs/{slug}/join")
    created = client.post(
        f"/api/v1/clubs/{slug}/reviews",
        json={"rating": 5, "read_pages": 100, "text": "Отзыв с фото"},
    )
    assert created.status_code == 201
    assert created.json()["reviewer_avatar_url"].endswith("/book-club-media/avatars/1/test.webp")

    listed = client.get(f"/api/v1/clubs/{slug}/reviews").json()
    assert listed["items"][0]["reviewer_avatar_url"].endswith(
        "/book-club-media/avatars/1/test.webp"
    )
