import json
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.repositories.cart_repository import CartRepository
from app.tests.test_cart_router import configure_cart_data

client = TestClient(app)
EMAIL = "liam.vance.kelowna@gmail.com"
ITEM = {"restaurant_id": "rest-69dccb8159c94eb", "menu_item_id": "menu-8bad2fa32f89415"}


@pytest.mark.parametrize("quantity", [0, -1, 51, 1.5, True, "2", None])
def test_invalid_add_keeps_stored_cart(monkeypatch, tmp_path, users_path, auth_headers, quantity):
    configure_cart_data(monkeypatch, tmp_path)
    headers = auth_headers(EMAIL)
    assert client.post("/cart/items", json={**ITEM, "quantity": 2}, headers=headers).status_code == 201
    path = tmp_path / "carts.json"
    before = path.read_bytes()
    response = client.post("/cart/items", json={**ITEM, "quantity": quantity}, headers=headers)
    assert response.status_code == 422
    assert path.read_bytes() == before


@pytest.mark.parametrize("headers", [{}, {"X-Customer-Email": EMAIL}, {"Authorization": "Bearer invalid"}])
def test_cart_identity_cannot_be_supplied_by_client(monkeypatch, tmp_path, users_path, headers):
    configure_cart_data(monkeypatch, tmp_path)
    response = client.post("/cart/items", json=ITEM, headers=headers)
    assert response.status_code == 401
    assert not (tmp_path / "carts.json").exists()


def test_inactive_customer_token_cannot_change_cart(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    headers = auth_headers(EMAIL)
    records = json.loads(users_path.read_text())
    records[0]["active"] = False
    users_path.write_text(json.dumps(records), encoding="utf-8")
    response = client.post("/cart/items", json=ITEM, headers=headers)
    assert response.status_code == 401
    assert CartRepository(tmp_path / "carts.json").get_active(EMAIL) is None


@pytest.mark.parametrize("quantity", [-1, 51, 1.5, True, "2", None])
def test_invalid_update_keeps_stored_cart(monkeypatch, tmp_path, users_path, auth_headers, quantity):
    configure_cart_data(monkeypatch, tmp_path)
    headers = auth_headers(EMAIL)
    assert client.post("/cart/items", json=ITEM, headers=headers).status_code == 201
    path = tmp_path / "carts.json"
    before = path.read_bytes()
    response = client.patch(
        f"/cart/items/{ITEM['menu_item_id']}", json={"quantity": quantity}, headers=headers
    )
    assert response.status_code == 422
    assert path.read_bytes() == before


def test_second_customer_cannot_edit_owner_cart(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    assert client.post("/cart/items", json=ITEM, headers=auth_headers(EMAIL)).status_code == 201
    records = json.loads(users_path.read_text())
    records.append({**records[0], "email": "second.customer@example.com"})
    users_path.write_text(json.dumps(records), encoding="utf-8")
    login = client.post("/auth/login", json={"email": records[-1]["email"], "password": "Cedar-Forest"})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    path = tmp_path / "carts.json"
    before = path.read_bytes()
    responses = [
        client.patch(f"/cart/items/{ITEM['menu_item_id']}", json={"quantity": 4}, headers=headers),
        client.delete(f"/cart/items/{ITEM['menu_item_id']}", headers=headers),
        client.delete("/cart", headers=headers),
    ]
    assert [response.status_code for response in responses] == [404, 404, 404]
    assert path.read_bytes() == before


def test_cart_and_checkout_resolve_the_same_storage(monkeypatch, tmp_path):
    from app.core.config import get_cart_path, get_carts_path

    path = tmp_path / "shared-carts.json"
    monkeypatch.delenv("CART_DATA_PATH", raising=False)
    monkeypatch.setenv("CARTS_DATA_PATH", str(path))
    assert get_cart_path() == path.resolve()
    assert get_carts_path() == get_cart_path()
    other = tmp_path / "singular-carts.json"
    monkeypatch.setenv("CART_DATA_PATH", str(other))
    assert get_cart_path() == other.resolve()
    assert get_carts_path() == get_cart_path()
