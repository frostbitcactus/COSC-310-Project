from app.repositories.cart_repository import CartRepository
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
    assert added.json()["cart_id"]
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


def test_authenticated_cart_changes_survive_reopening_storage(
    monkeypatch,
    tmp_path,
    users_path,
    auth_headers,
    menu_path,
    restaurants_path,
):
    restaurant_id = "rest-69dccb8159c94eb"
    item_id = "menu-8bad2fa32f89415"
    cart_path = tmp_path / "carts.json"
    monkeypatch.setenv("CART_DATA_PATH", str(cart_path))
    monkeypatch.setenv("MENU_ITEMS_DATA_PATH", str(menu_path))
    monkeypatch.setenv("RESTAURANTS_DATA_PATH", str(restaurants_path))
    headers = auth_headers("liam.vance.kelowna@gmail.com")

    menu_item = client.get(f"/restaurants/{restaurant_id}/menu/{item_id}")
    assert menu_item.status_code == 200

    added = client.post(
        "/cart/items",
        json={
            "restaurant_id": restaurant_id,
            "menu_item_id": item_id,
            "quantity": 2,
        },
        headers=headers,
    )
    assert added.status_code == 201

    changed = client.patch(
        f"/cart/items/{item_id}",
        json={"quantity": 3},
        headers=headers,
    )
    assert changed.status_code == 200

    reopened_cart = CartRepository(cart_path).get_active("liam.vance.kelowna@gmail.com")
    assert reopened_cart is not None
    assert reopened_cart.items[0].quantity == 3

    reopened_response = client.get("/cart", headers=headers)
    assert reopened_response.status_code == 200
    assert reopened_response.json()["subtotal"] == "38.85"
    assert reopened_response.json()["total"] == "46.50"
    assert reopened_response.json() == changed.json()
def test_get_cart_returns_404_when_empty(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    response = client.get("/cart", headers=headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Active cart not found"


def test_unavailable_item_is_rejected(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    path = tmp_path / "menu_items.json"
    items = json.loads(path.read_text(encoding="utf-8"))
    items[0]["available"] = False
    path.write_text(json.dumps(items), encoding="utf-8")
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    response = client.post(
        "/cart/items",
        json={"restaurant_id": items[0]["restaurant_id"], "menu_item_id": items[0]["id"], "quantity": 1},
        headers=headers,
    )
    assert response.status_code == 422
    assert not (tmp_path / "carts.json").exists()


def test_mixed_restaurants_leave_cart_unchanged(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    headers = auth_headers("liam.vance.kelowna@gmail.com")
    first_item = {"restaurant_id": "rest-69dccb8159c94eb", "menu_item_id": "menu-8bad2fa32f89415"}
    first = client.post("/cart/items", json={**first_item, "quantity": 2}, headers=headers)
    assert first.status_code == 201

    menu_path = tmp_path / "menu_items.json"
    restaurant_path = tmp_path / "restaurants.json"
    menus = json.loads(menu_path.read_text(encoding="utf-8"))
    restaurants = json.loads(restaurant_path.read_text(encoding="utf-8"))

    second_restaurant = {**restaurants[0], "id": "rest-222222222222222", "name": "Another Restaurant"}
    second_item = {**menus[0], "id": "menu-222222222222222", "restaurant_id": second_restaurant["id"]}
    restaurants.append(second_restaurant)
    menus.append(second_item)
    restaurant_path.write_text(json.dumps(restaurants), encoding="utf-8")
    menu_path.write_text(json.dumps(menus), encoding="utf-8")

    cart_path = tmp_path / "carts.json"
    original = cart_path.read_bytes()
    response = client.post(
        "/cart/items",
        json={"restaurant_id": second_restaurant["id"], "menu_item_id": second_item["id"], "quantity": 1},
        headers=headers,
    )

    assert response.status_code == 422
    assert cart_path.read_bytes() == original
    saved = client.get("/cart", headers=headers)
    assert saved.status_code == 200
    assert saved.json()["restaurant_id"] == first_item["restaurant_id"]
    assert saved.json()["items"][0]["quantity"] == 2
