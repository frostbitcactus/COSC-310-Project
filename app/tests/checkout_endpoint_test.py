from app.tests.order_flow_fixtures import order_flow

def test_anonymous_checkout_is_rejected(order_flow):
    assert order_flow["client"].post("/checkout").status_code == 401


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


def test_save_failure_creates_no_order(order_flow, monkeypatch):
    from app.repositories.order_repository import OrderRepository
    f = order_flow

    def fail(self, orders):
        raise OSError("Disk full")

    monkeypatch.setattr(OrderRepository, "save_orders", fail)
    assert f["client"].post("/checkout", headers=f["headers"]).status_code == 503
    assert f["orders"].load_orders() == []
    assert f["carts"].get_active(f["email"]) is not None


def test_retry_after_close_failure_closes_the_cart_and_returns_the_saved_order(order_flow, monkeypatch):
    from app.repositories.cart_repository import CartRepository
    f = order_flow
    close_active = CartRepository.close_active
    calls = []

    def fail_once(self, cart_id):
        calls.append(cart_id)
        if len(calls) == 1:
            raise OSError("Disk full")
        return close_active(self, cart_id)

    monkeypatch.setattr(CartRepository, "close_active", fail_once)
    first = f["client"].post("/checkout", headers=f["headers"])
    assert first.status_code == 503
    saved_id = first.json()["detail"]["order_id"]
    assert f["carts"].get_active(f["email"]) is not None

    retry = f["client"].post("/checkout", headers=f["headers"])
    assert retry.status_code == 201
    assert retry.json()["order_id"] == saved_id
    assert f["carts"].get_active(f["email"]) is None
    assert [order["order_id"] for order in f["orders"].load_orders()] == [saved_id]
