import json

import pytest

from app.tests.order_flow_fixtures import order_flow

SNAPSHOT_FIELDS = ["restaurant_name", "delivery_address", "subtotal", "tax", "delivery_fee"]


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
    f["users"].deactivate_user(f["customer"].email)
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

    monkeypatch.setattr(CartRepository, "close_active", fail)
    first = f["client"].post("/checkout", headers=f["headers"])
    assert first.status_code == 503
    saved_id = first.json()["detail"]["order_id"]
    assert f["orders"].get_by_id(saved_id) is not None
    retry = f["client"].post("/checkout", headers=f["headers"])
    assert retry.status_code == 503
    assert retry.json()["detail"]["order_id"] == saved_id
    assert len(f["orders"].load_orders()) == 1


def test_orders_saved_before_the_snapshot_fields_stay_readable_next_to_new_ones(order_flow):
    f = order_flow
    new_order = f["client"].post("/checkout", headers=f["headers"]).json()
    legacy = {key: value for key, value in new_order.items() if key not in SNAPSHOT_FIELDS}
    legacy["order_id"] = "order-0000000000000aa"
    f["paths"]["orders"].write_text(json.dumps([legacy] + json.loads(f["paths"]["orders"].read_text())))
    f["users"].update_user(f["email"], {"address": "99 New Street"})

    history = f["client"].get("/orders", headers=f["headers"])
    assert history.status_code == 200
    assert [order["order_id"] for order in history.json()] == [new_order["order_id"], legacy["order_id"]]

    detail = f["client"].get(f"/orders/{legacy['order_id']}", headers=f["headers"])
    assert detail.status_code == 200
    assert all(detail.json()[field] is None for field in SNAPSHOT_FIELDS)
    assert f["client"].get(f"/orders/{new_order['order_id']}", headers=f["headers"]).json() == new_order
