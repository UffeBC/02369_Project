"""Tests for the categories API."""

from fastapi.testclient import TestClient


def test_delete_empty_category(client: TestClient) -> None:
    category = client.post("/api/categories", json={"name": "Bread"}).json()

    response = client.delete(f"/api/categories/{category['id']}")

    assert response.status_code == 204
    assert client.get("/api/categories").json() == []


def test_delete_category_with_products_is_blocked(client: TestClient) -> None:
    # D4: a category that still has products cannot be deleted.
    category = client.post("/api/categories", json={"name": "Bread"}).json()
    client.post("/api/products", json={"name": "Rye bread", "category_id": category["id"]})

    response = client.delete(f"/api/categories/{category['id']}")

    assert response.status_code == 409
    assert [row["name"] for row in client.get("/api/categories").json()] == ["Bread"]


def test_delete_missing_category(client: TestClient) -> None:
    assert client.delete("/api/categories/999").status_code == 404


def test_duplicate_category_name_is_rejected(client: TestClient) -> None:
    client.post("/api/categories", json={"name": "Bread"})

    assert client.post("/api/categories", json={"name": "Bread"}).status_code == 409
