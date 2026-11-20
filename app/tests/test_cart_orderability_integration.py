import json

from fastapi.testclient import TestClient

from app.main import app
from app.repositories.cart_repository import CartRepository
from app.repositories.user_repository import UserRepository


client = TestClient(app)
CUSTOMER_EMAIL = "liam.vance.kelowna@gmail.com"
CUSTOMER_ID = "user-0c1a2b3c4d5e6f7"


def configure_paths(monkeypatch, tmp_path, menu_path, restaurants_path):
    cart_path = tmp_path / "carts.json"
    monkeypatch.setenv("CART_DATA_PATH", str(cart_path))
    monkeypatch.setenv("MENU_ITEMS_DATA_PATH", str(menu_path))
    monkeypatch.setenv("RESTAURANTS_DATA_PATH", str(restaurants_path))
    return cart_path


def test_unavailable_menu_item_cannot_be_added_to_cart(
    monkeypatch,
    tmp_path,
    users_path,
    auth_headers,
    menu_path,
    menu_item_records,
    restaurants_path,
):
    cart_path = configure_paths(monkeypatch, tmp_path, menu_path, restaurants_path)
    menu_item_records[0]["available"] = False
    menu_path.write_text(json.dumps(menu_item_records), encoding="utf-8")

    response = client.post(
        "/cart/items",
        json={
            "restaurant_id": menu_item_records[0]["restaurant_id"],
            "menu_item_id": menu_item_records[0]["id"],
            "quantity": 1,
        },
        headers=auth_headers(CUSTOMER_EMAIL),
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Menu item is not orderable"
    assert CartRepository(cart_path).get_active(CUSTOMER_EMAIL) is None


def test_menu_item_cannot_be_added_under_another_restaurant(
    monkeypatch,
    tmp_path,
    users_path,
    auth_headers,
    menu_path,
    menu_item_records,
    restaurants_path,
):
    cart_path = configure_paths(monkeypatch, tmp_path, menu_path, restaurants_path)
    menu_item = menu_item_records[0]
    other_restaurant_id = menu_item_records[1]["restaurant_id"]

    response = client.post(
        "/cart/items",
        json={
            "restaurant_id": other_restaurant_id,
            "menu_item_id": menu_item["id"],
            "quantity": 1,
        },
        headers=auth_headers(CUSTOMER_EMAIL),
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Menu item is not orderable"
    assert CartRepository(cart_path).get_active(CUSTOMER_EMAIL) is None


def test_deactivated_customer_cannot_add_menu_item_to_cart(
    monkeypatch,
    tmp_path,
    users_path,
    auth_headers,
    menu_path,
    menu_item_record,
    restaurants_path,
):
    cart_path = configure_paths(monkeypatch, tmp_path, menu_path, restaurants_path)
    headers = auth_headers(CUSTOMER_EMAIL)
    assert UserRepository(users_path).deactivate_user(CUSTOMER_ID) is not None

    response = client.post(
        "/cart/items",
        json={
            "restaurant_id": menu_item_record["restaurant_id"],
            "menu_item_id": menu_item_record["id"],
            "quantity": 1,
        },
        headers=headers,
    )

    assert response.status_code == 401
    assert CartRepository(cart_path).get_active(CUSTOMER_EMAIL) is None
