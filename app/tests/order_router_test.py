import pytest

from app.repositories.order_repository import OrderRepository
from app.tests.order_flow_fixtures import order_flow


def test_real_registration_menu_cart_checkout_and_order_reload(order_flow):
    f = order_flow
    menu = f["client"].get(f"/restaurants/{f['cart'].restaurant_id}/menu")
    assert menu.status_code == 200
    assert f["cart"].items[0].menu_item_id == menu.json()[0]["id"]
    response = f["client"].post("/checkout", headers=f["headers"], json={"total_price": 0.01})
    assert response.status_code == 201, response.text
    order = response.json()
    assert order["customer_id"] == f["email"]
    assert order["total_price"] == 32.0  # 25.90 food + 3.11 tax + 2.99 delivery.
    assert f["carts"].get_active(f["email"]) is None
    reopened = OrderRepository(f["paths"]["orders"])
    assert reopened.get_by_id(order["order_id"])["order_id"] == order["order_id"]
    result = f["client"].get(f"/orders/{order['order_id']}", headers=f["headers"])
    assert result.status_code == 200
    assert result.json() == order
    history = f["client"].get("/orders", headers=f["headers"]).json()
    assert history == [order]


@pytest.mark.parametrize("path", ["/checkout", "/orders", "/orders/order-fffffffffffffff"])
def test_anonymous_reads_are_rejected(order_flow, path):
    assert order_flow["client"].get(path).status_code == 401


def test_anonymous_checkout_is_rejected(order_flow):
    assert order_flow["client"].post("/checkout").status_code == 401


def test_other_customer_cannot_read_saved_order(order_flow):
    f = order_flow
    order = f["client"].post("/checkout", headers=f["headers"]).json()
    # Register and authenticate a second real customer.
    body = {"email": "second@example.com", "password": "Second-password-123",
            "full_name": "Second Customer", "phone_number": "250-555-0123", "address": "2 Main Street"}
    assert f["client"].post("/auth/register", json=body).status_code == 201
    token = f["client"].post("/auth/login", json={"email": body["email"], "password": body["password"]}).json()["access_token"]
    headers = {"Authorization": "Bearer " + token}
    assert f["client"].get(f"/orders/{order['order_id']}", headers=headers).status_code == 403
    assert f["client"].get("/orders", headers=headers).json() == []


def test_unknown_order_returns_404(order_flow):
    f = order_flow
    assert f["client"].get("/orders/order-fffffffffffffff", headers=f["headers"]).status_code == 404


def test_deactivated_customer_is_rejected_with_existing_token(order_flow):
    f = order_flow
    f["users"].deactivate_user(f["customer"].id)
    assert f["client"].post("/checkout", headers=f["headers"]).status_code == 401


def test_save_failure_returns_503_and_keeps_cart(order_flow, monkeypatch):
    from app.repositories.order_repository import OrderRepository
    f = order_flow

    def fail(self, orders):
        raise OSError("Disk full")

    before = f["paths"]["carts"].read_bytes()
    monkeypatch.setattr(OrderRepository, "save_orders", fail)
    response = f["client"].post("/checkout", headers=f["headers"])
    assert response.status_code == 503
    assert f["paths"]["carts"].read_bytes() == before


def test_close_failure_returns_saved_order_and_prevents_duplicate_retry(order_flow, monkeypatch):
    from app.repositories.cart_repository import CartRepository
    f = order_flow

    def fail(self, cart):
        raise OSError("Disk full")

    monkeypatch.setattr(CartRepository, "save", fail)
    first = f["client"].post("/checkout", headers=f["headers"])
    assert first.status_code == 503
    saved_id = first.json()["detail"]["order_id"]
    assert f["orders"].get_by_id(saved_id) is not None
    retry = f["client"].post("/checkout", headers=f["headers"])
    assert retry.status_code == 400
    assert len(f["orders"].load_orders()) == 1
