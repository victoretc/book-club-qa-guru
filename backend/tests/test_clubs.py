from fastapi.testclient import TestClient

from tests.conftest import make_club


def test_list_seeded_clubs(client: TestClient) -> None:
    response = client.get("/api/v1/clubs")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 4
    assert body["page"] == 1
    assert body["size"] == 50
    assert body["pages"] == 1
    assert {club["slug"] for club in body["items"]} == {
        "lessons-learned-in-software-testing",
        "iskusstvo-testirovaniya",
        "kluchevye-processy-testirovaniya",
        "practitioners-guide-software-test-design",
    }


def test_list_paginates(client: TestClient) -> None:
    response = client.get("/api/v1/clubs", params={"page": 2, "size": 2})

    body = response.json()
    assert body["total"] == 4
    assert body["pages"] == 2
    assert len(body["items"]) == 2


def test_list_filters_by_category(client: TestClient) -> None:
    testing = client.get("/api/v1/clubs", params={"category": "testing"}).json()
    design = client.get("/api/v1/clubs", params={"category": "design"}).json()

    assert testing["total"] == 4
    assert design["total"] == 0


def test_list_searches_by_title_and_authors(client: TestClient) -> None:
    by_title = client.get("/api/v1/clubs", params={"q": "ключевые"}).json()
    by_author = client.get("/api/v1/clubs", params={"q": "рекс"}).json()
    by_latin_author = client.get("/api/v1/clubs", params={"q": "rex"}).json()

    assert [club["slug"] for club in by_title["items"]] == ["kluchevye-processy-testirovaniya"]
    assert [club["slug"] for club in by_author["items"]] == ["kluchevye-processy-testirovaniya"]
    assert [club["slug"] for club in by_latin_author["items"]] == [
        "kluchevye-processy-testirovaniya"
    ]


def test_list_search_tolerates_typos(client: TestClient) -> None:
    response = client.get("/api/v1/clubs", params={"q": "ключевые процесы"})

    assert [club["slug"] for club in response.json()["items"]] == [
        "kluchevye-processy-testirovaniya"
    ]


def test_create_club(empty_client: TestClient) -> None:
    response = empty_client.post("/api/v1/clubs", json=make_club())

    assert response.status_code == 201
    body = response.json()
    assert body["slug"] == "iskusstvo-testirovaniya-programm"
    assert body["club_type"] == "book"
    assert body["book_title"] == "Искусство тестирования программ"
    assert body["members_count"] == 0
    assert body["member_names"] == []
    assert body["telegram_chat_link"] is None
    assert (
        response.headers["location"]
        == "http://testserver/api/v1/clubs/iskusstvo-testirovaniya-programm"
    )
    assert empty_client.get("/api/v1/clubs").json()["total"] == 1


def test_create_club_keeps_explicit_book_title(empty_client: TestClient) -> None:
    response = empty_client.post(
        "/api/v1/clubs",
        json=make_club(title="Клуб по книге", book_title="Искусство тестирования программ"),
    )

    assert response.json()["book_title"] == "Искусство тестирования программ"


def test_create_duplicate_club_returns_conflict(empty_client: TestClient) -> None:
    assert empty_client.post("/api/v1/clubs", json=make_club()).status_code == 201

    response = empty_client.post(
        "/api/v1/clubs",
        json=make_club(title="Клуб по книге", book_title="Искусство тестирования программ"),
    )

    assert response.status_code == 409
    assert response.json()["detail"]["existing_slug"] == "iskusstvo-testirovaniya-programm"


def test_create_club_with_unknown_category(empty_client: TestClient) -> None:
    response = empty_client.post("/api/v1/clubs", json=make_club(categories=["testing", "cooking"]))

    assert response.status_code == 422
    assert response.json()["detail"]["unknown_categories"] == ["cooking"]


def test_create_club_without_categories(empty_client: TestClient) -> None:
    response = empty_client.post("/api/v1/clubs", json=make_club(categories=[]))
    assert response.status_code == 201
    assert response.json()["categories"] == []


def test_create_club_with_invalid_year(empty_client: TestClient) -> None:
    assert (
        empty_client.post("/api/v1/clubs", json=make_club(publication_year=999)).status_code == 422
    )


def test_same_title_different_authors_gets_unique_slug(empty_client: TestClient) -> None:
    assert empty_client.post("/api/v1/clubs", json=make_club()).status_code == 201

    response = empty_client.post("/api/v1/clubs", json=make_club(book_authors="Другой автор"))

    assert response.status_code == 201
    assert response.json()["slug"] == "iskusstvo-testirovaniya-programm-2"


def test_get_club(client: TestClient) -> None:
    response = client.get("/api/v1/clubs/iskusstvo-testirovaniya")

    assert response.status_code == 200
    assert response.json()["members_count"] == 1


def test_get_unknown_club_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/clubs/missing")

    assert response.status_code == 404


def test_update_club(client: TestClient) -> None:
    response = client.patch(
        "/api/v1/clubs/iskusstvo-testirovaniya",
        json={"title": "Новое название", "telegram_chat_link": "https://t.me/+new"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Новое название"
    assert body["telegram_chat_link"] == "https://t.me/+new"
    assert body["slug"] == "iskusstvo-testirovaniya"
    assert body["book_authors"] == "Гленфорд Майерс, Кори Сандлер, и Том Баджетт"


def test_update_can_clear_telegram_link(client: TestClient) -> None:
    response = client.patch(
        "/api/v1/clubs/iskusstvo-testirovaniya", json={"telegram_chat_link": None}
    )

    assert response.status_code == 200
    assert response.json()["telegram_chat_link"] is None


def test_update_ignores_null_for_required_fields(client: TestClient) -> None:
    response = client.patch("/api/v1/clubs/iskusstvo-testirovaniya", json={"title": None})

    assert response.status_code == 200
    assert response.json()["title"] == "Искусство тестирования программ"


def test_update_with_unknown_category(client: TestClient) -> None:
    response = client.patch(
        "/api/v1/clubs/iskusstvo-testirovaniya", json={"categories": ["cooking"]}
    )

    assert response.status_code == 422


def test_update_to_duplicate_book_returns_conflict(client: TestClient) -> None:
    response = client.patch(
        "/api/v1/clubs/iskusstvo-testirovaniya",
        json={"book_title": "Ключевые процессы тестирования", "book_authors": "Рекс Блэк"},
    )

    assert response.status_code == 409
    assert response.json()["detail"]["existing_slug"] == "kluchevye-processy-testirovaniya"


def test_update_unknown_club_returns_404(client: TestClient) -> None:
    response = client.patch("/api/v1/clubs/missing", json={"title": "Новое название"})

    assert response.status_code == 404


def test_delete_club(client: TestClient) -> None:
    assert client.delete("/api/v1/clubs/iskusstvo-testirovaniya").status_code == 204

    assert client.get("/api/v1/clubs/iskusstvo-testirovaniya").status_code == 404
    assert client.delete("/api/v1/clubs/iskusstvo-testirovaniya").status_code == 404
