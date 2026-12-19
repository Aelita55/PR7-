"""Тесты API (pytest)."""
import pytest

from app.main import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def auth_headers(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "secret"},
    )
    token = resp.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_login_success(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "secret"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.get_json()


def test_login_failure(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "wrong"},
    )
    assert resp.status_code == 401


def test_protected_without_token(client):
    resp = client.get("/api/v1/products")
    assert resp.status_code == 401


def test_protected_with_token(client, auth_headers):
    resp = client.get("/api/v1/products", headers=auth_headers)
    assert resp.status_code == 200


def test_create_product(client, auth_headers):
    payload = {
        "name": "Ноутбук",
        "price": 79999.99,
        "category": "Электроника",
        "stock": 15,
    }
    resp = client.post("/api/v1/products", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["name"] == "Ноутбук"
    assert data["price"] == 79999.99
    assert "id" in data


def test_get_nonexistent_product(client, auth_headers):
    resp = client.get("/api/v1/products/999999", headers=auth_headers)
    assert resp.status_code == 404


def test_update_product(client, auth_headers):
    create = client.post(
        "/api/v1/products",
        json={"name": "A", "price": 10.0, "category": "X", "stock": 1},
        headers=auth_headers,
    )
    pid = create.get_json()["id"]

    resp = client.put(
        f"/api/v1/products/{pid}",
        json={"name": "B", "price": 20.0, "category": "Y", "stock": 2},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.get_json()["name"] == "B"


def test_delete_product(client, auth_headers):
    create = client.post(
        "/api/v1/products",
        json={"name": "ToDelete", "price": 1.0, "category": "Z", "stock": 0},
        headers=auth_headers,
    )
    pid = create.get_json()["id"]

    resp = client.delete(f"/api/v1/products/{pid}", headers=auth_headers)
    assert resp.status_code == 204

    resp2 = client.get(f"/api/v1/products/{pid}", headers=auth_headers)
    assert resp2.status_code == 404


def test_validation_error(client, auth_headers):
    resp = client.post(
        "/api/v1/products",
        json={"name": "", "price": -5, "category": "", "stock": -1},
        headers=auth_headers,
    )
    assert resp.status_code == 400
    assert "errors" in resp.get_json()
