import pytest

from app.tests.order_flow_fixtures import order_flow


@pytest.mark.parametrize("path", ["/checkout", "/orders", "/orders/order-fffffffffffffff"])
def test_anonymous_reads_are_rejected(order_flow, path):
    assert order_flow["client"].get(path).status_code == 401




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






