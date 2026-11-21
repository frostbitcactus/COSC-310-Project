import json

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
RESTAURANT_ID = "rest-69dccb8159c94eb"
ITEM_ID = "menu-8bad2fa32f89415"


def setup_cart_files(monkeypatch, tmp_path):
    cart_path = tmp_path / "carts.json"
    menu_path = tmp_path / "menu_items.json"
    restaurant_path = tmp_path / "restaurants.json"
    menu_path.write_text(
        json.dumps(
            [
                {
                    "id": ITEM_ID,
                    "restaurant_id": RESTAURANT_ID,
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
                    "id": RESTAURANT_ID,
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
    return cart_path


def add_item(headers, quantity=2):
    return client.post(
        "/cart/items",
        json={
            "restaurant_id": RESTAURANT_ID,
            "menu_item_id": ITEM_ID,
            "quantity": quantity,
        },
        headers=headers,
    )


def test_quantity_update_and_zero_removal(monkeypatch, tmp_path, users_path, auth_headers):
    setup_cart_files(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    assert add_item(headers).status_code == 201

    updated = client.patch(
        f"/cart/items/{ITEM_ID}",
        json={"quantity": 4},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["items"][0]["quantity"] == 4

    removed = client.patch(
        f"/cart/items/{ITEM_ID}",
        json={"quantity": 0},
        headers=headers,
    )
    assert removed.status_code == 200
    assert removed.json()["items"] == []
    assert removed.json()["restaurant_id"] is None


def test_invalid_quantity_is_rejected(monkeypatch, tmp_path, users_path, auth_headers):
    setup_cart_files(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    add_item(headers)

    response = client.patch(
        f"/cart/items/{ITEM_ID}",
        json={"quantity": 51},
        headers=headers,
    )

    assert response.status_code == 422


def test_customer_cannot_update_another_customers_cart(monkeypatch, tmp_path, users_path, auth_headers):
    cart_path = setup_cart_files(monkeypatch, tmp_path)
    owner_headers = auth_headers("liam.vance.kelowna@gmail.com")
    added = add_item(owner_headers)

    response = client.patch(
        f"/cart/items/{ITEM_ID}",
        json={"quantity": 4},
        headers=auth_headers("noah.lindqvist.yeg@gmail.com"),
    )

    assert response.status_code == 403
    stored = json.loads(cart_path.read_text(encoding="utf-8"))
    assert stored[0]["customer_email"] == "liam.vance.kelowna@gmail.com"
    assert stored[0]["items"][0]["quantity"] == 2
    assert added.status_code == 201


def test_remove_clear_unknown_and_persistence(monkeypatch, tmp_path, users_path, auth_headers):
    setup_cart_files(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    add_item(headers)

    missing = client.delete("/cart/items/menu-000000000000000", headers=headers)
    assert missing.status_code == 404

    removed = client.delete(f"/cart/items/{ITEM_ID}", headers=headers)
    assert removed.status_code == 200
    assert removed.json()["items"] == []

    added = add_item(headers)
    assert added.status_code == 201
    cleared = client.delete("/cart", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["items"] == []
    assert cleared.json()["restaurant_id"] is None

    reopened = client.get("/cart", headers=headers)
    assert reopened.status_code == 200
    assert reopened.json()["items"] == []


def test_quantity_change_updates_totals_and_persists(monkeypatch, tmp_path, users_path, auth_headers):
    setup_cart_files(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    assert add_item(headers, quantity=2).status_code == 201

    response = client.patch(
        f"/cart/items/{ITEM_ID}",
        json={"quantity": 4},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["items"][0]["quantity"] == 4
    assert response.json()["subtotal"] == "74.00"
    assert response.json()["tax"] == "8.88"
    assert response.json()["delivery_fee"] == "3.00"
    assert response.json()["total"] == "85.88"

    saved = client.get("/cart", headers=headers)
    assert saved.status_code == 200
    assert saved.json()["items"][0]["quantity"] == 4
    assert saved.json()["total"] == "85.88"


def test_invalid_quantity_preserves_saved_cart(monkeypatch, tmp_path, users_path, auth_headers):
    cart_path = setup_cart_files(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    assert add_item(headers, quantity=2).status_code == 201
    original = cart_path.read_bytes()

    response = client.patch(
        f"/cart/items/{ITEM_ID}",
        json={"quantity": 51},
        headers=headers,
    )
    assert response.status_code == 422
    assert cart_path.read_bytes() == original
