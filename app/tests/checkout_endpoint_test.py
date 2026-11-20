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
    assert retry.status_code == 400
    assert len(f["orders"].load_orders()) == 1


