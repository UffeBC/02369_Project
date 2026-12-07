"""Tests for the products API (task 9)."""

from fastapi.testclient import TestClient


def test_create_product(client: TestClient) -> None:
    response = client.post("/api/products", json={"name": "Rye bread"})

    assert response.status_code == 201
    assert response.json()["name"] == "Rye bread"
    assert response.json()["active"] is True


def test_create_product_trims_name(client: TestClient) -> None:
    response = client.post("/api/products", json={"name": "  Rye bread  "})

    assert response.status_code == 201
    assert response.json()["name"] == "Rye bread"


def test_create_product_rejects_blank_name(client: TestClient) -> None:
    response = client.post("/api/products", json={"name": " "})

    assert response.status_code == 422


def test_create_product_rejects_unknown_category(client: TestClient) -> None:
    response = client.post("/api/products", json={"name": "Rye bread", "category_id": 999})

    assert response.status_code == 400


def test_disable_product(client: TestClient) -> None:
    product_id = client.post("/api/products", json={"name": "Rye bread"}).json()["id"]

    response = client.patch(f"/api/products/{product_id}/availability", json={"active": False})

    assert response.status_code == 200
    assert response.json()["active"] is False


def test_create_product_rejects_long_name(client: TestClient) -> None:
    response = client.post("/api/products", json={"name": "a" * 101})

    assert response.status_code == 422


def test_create_product_rejects_duplicate_name(client: TestClient) -> None:
    client.post("/api/products", json={"name": "Rye bread"})
    response = client.post("/api/products", json={"name": " rye BREAD "})

    assert response.status_code == 409


def test_duplicate_check_handles_danish_letters(client: TestClient) -> None:
    client.post("/api/products", json={"name": "Græskarkerne Rugbrød"})
    response = client.post("/api/products", json={"name": "GRÆSKARKERNE RUGBRØD"})

    assert response.status_code == 409


def test_get_product(client: TestClient) -> None:
    product_id = client.post("/api/products", json={"name": "Rye bread"}).json()["id"]

    response = client.get(f"/api/products/{product_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Rye bread"


def test_get_missing_product(client: TestClient) -> None:
    response = client.get("/api/products/999")

    assert response.status_code == 404


def test_rename_product(client: TestClient) -> None:
    product_id = client.post("/api/products", json={"name": "Rye bread"}).json()["id"]

    response = client.patch(f"/api/products/{product_id}", json={"name": "Sourdough rye"})

    assert response.status_code == 200
    assert response.json()["name"] == "Sourdough rye"

def test_rename_to_existing_name_is_rejected(client: TestClient) -> None:
    client.post("/api/products", json={"name": "Rye bread"})
    croissant_id = client.post("/api/products", json={"name": "Croissant"}).json()["id"]

    response = client.patch(f"/api/products/{croissant_id}", json={"name": "rye bread"})

    assert response.status_code == 409


def test_rename_product_to_own_name(client: TestClient) -> None:
    product_id = client.post("/api/products", json={"name": "Rye bread"}).json()["id"]

    response = client.patch(f"/api/products/{product_id}", json={"name": "Rye Bread"})

    assert response.status_code == 200


def test_edit_product_can_clear_category(client: TestClient) -> None:
    category = client.post("/api/categories", json={"name": "Bread"}).json()
    product = client.post(
        "/api/products",
        json={"name": "Rye bread", "category_id": category["id"]},
    ).json()

    response = client.patch(
        f"/api/products/{product['id']}",
        json={"category_id": None},
    )

    assert response.status_code == 200
    assert response.json()["category_id"] is None


def test_edit_missing_product(client: TestClient) -> None:
    response = client.patch("/api/products/999", json={"name": "Bagel"})

    assert response.status_code == 404
