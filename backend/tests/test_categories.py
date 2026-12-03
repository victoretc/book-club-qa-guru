from fastapi.testclient import TestClient


def test_list_categories(client: TestClient) -> None:
    response = client.get("/api/v1/categories")

    assert response.status_code == 200
    assert response.json() == [
        {"slug": "testing", "name": "Тестирование", "position": 1},
        {"slug": "design", "name": "Дизайн", "position": 2},
    ]
