import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.cart_repository import CartRepository
from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.services.checkout_service import CheckoutService
from app.services.cart_service import CartService
from app.services.menu_item_read_service import MenuItemReadService
from app.repositories.user_repository import UserRepository


@pytest.fixture
def order_flow(tmp_path, monkeypatch, restaurants_path, menu_item_records):
    restaurant_records = json.loads(restaurants_path.read_text())
    paths = {name: tmp_path / (name + ".json") for name in ["users", "carts", "orders", "restaurants", "menu_items"]}
    for name, records in [
        ("users", []), ("carts", []), ("orders", []),
        ("restaurants", restaurant_records), ("menu_items", menu_item_records),
    ]:
        paths[name].write_text(json.dumps(records), encoding="utf-8")
        monkeypatch.setenv(name.upper() + "_DATA_PATH", str(paths[name]))

    client = TestClient(app)
    email = "orders@example.com"
    body = {
        "email": email, "password": "My-order-password-123", "full_name": "Order Tester",
        "phone_number": "250-555-0123", "address": "1 Main Street",
    }
    registered = client.post("/auth/register", json=body)
    assert registered.status_code == 201, registered.text
    login = client.post("/auth/login", json={"email": email, "password": body["password"]})
    assert login.status_code == 200, login.text
    headers = {"Authorization": "Bearer " + login.json()["access_token"]}
    users = UserRepository(paths["users"])

    class CustomerReader:
        def is_active(self, customer_email):
            user = users.get_by_email(customer_email)
            return user is not None and user.active

    menu = MenuItemReadService(MenuItemReadRepository(paths["menu_items"]), RestaurantRepository(paths["restaurants"]))

    class ItemReader:
        def get_orderable_item(self, restaurant_id, item_id):
            return menu.get_orderable_menu_item(restaurant_id, item_id)

    carts = CartRepository(paths["carts"])
    cart_service = CartService(carts, CustomerReader(), ItemReader())
    cart = cart_service.add_item(email, menu_item_records[0]["restaurant_id"], menu_item_records[0]["id"], 2)

    return {
        "client": client, "headers": headers, "email": email, "paths": paths,
        "cart": cart, "carts": carts, "orders": OrderRepository(paths["orders"]),
        "customer": users.get_by_email(email).to_reading(), "service": CheckoutService(carts, OrderRepository(paths["orders"]), RestaurantRepository(paths["restaurants"]), menu),
        "cart_service": cart_service, "menu_records": menu_item_records, "users": users,
    }
