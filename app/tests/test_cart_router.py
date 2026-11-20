import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def configure_cart_data(monkeypatch, tmp_path):
    cart_path = tmp_path / "carts.json"
    menu_path = tmp_path / "menu_items.json"
    restaurant_path = tmp_path / "restaurants.json"
    menu_path.write_text(
        json.dumps(
            [
                {
                    "id": "menu-8bad2fa32f89415",
                    "restaurant_id": "rest-69dccb8159c94eb",
                    "name": "Margherita Pizza",
                    "menu_category": "Pizza",
                    "original_price": 18.5,
                    "description": "Pizza",
                    "discount_fraction": 0.0,
                    "picture_path": "images/placeholder.png",
                    "available": True,
                }
            ]
        ),
        encoding="utf-8",
    )
    restaurant_path.write_text(
        json.dumps(
            [
                {
                    "id": "rest-69dccb8159c94eb",
                    "name": "Mama Rosa",
                    "cuisine": "Italian",
                    "rating": 4.5,
                    "review_count": 10,
                    "delivery_time_min": 20,
                    "delivery_time_max": 30,
                    "delivery_fee": 3,
                    "order_min_allowed_to_deliver": 15,
                    "address": "123 Main St",
                    "menu_categories": ["Pizza"],
                }
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CART_DATA_PATH", str(cart_path))
    monkeypatch.setenv("MENU_ITEMS_DATA_PATH", str(menu_path))
    monkeypatch.setenv("RESTAURANTS_DATA_PATH", str(restaurant_path))


def test_cart_retrieval_requires_authentication():
    response = client.get("/cart")
    assert response.status_code == 401


def test_add_and_retrieve_cart(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    added = client.post(
        "/cart/items",
        json={"restaurant_id": "rest-69dccb8159c94eb", "menu_item_id": "menu-8bad2fa32f89415", "quantity": 2},
        headers=headers,
    )
    assert added.status_code == 201
    assert added.json()["customer_email"] == "liam.vance.kelowna@gmail.com"
    retrieved = client.get("/cart", headers=headers)
    assert retrieved.status_code == 200
    assert retrieved.json()["items"][0]["quantity"] == 2


def test_repeated_add_updates_quantity(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    item = {"restaurant_id": "rest-69dccb8159c94eb", "menu_item_id": "menu-8bad2fa32f89415"}
    client.post("/cart/items", json={**item, "quantity": 2}, headers=headers)
    repeated = client.post("/cart/items", json={**item, "quantity": 3}, headers=headers)
    assert repeated.status_code == 201
    assert repeated.json()["items"][0]["quantity"] == 5


def test_unknown_item_is_rejected(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    response = client.post(
        "/cart/items",
        json={"restaurant_id": "rest-69dccb8159c94eb", "menu_item_id": "menu-missing", "quantity": 1},
        headers=auth_headers("liam.vance.kelowna@gmail.com"),
    )
    assert response.status_code == 422
