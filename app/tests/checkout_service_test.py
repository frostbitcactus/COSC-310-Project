import json

import pytest

from app.schemas.cart import CartStoredLine
from app.services.checkout_service import InvalidCheckout, OrderSaveFailed
from app.services.menu_item_service import MenuItemNotFoundError, MenuItemUnavailableError, RestaurantNotFoundError
from app.tests.order_flow_fixtures import order_flow


def test_checkout_recalculates_current_price_and_keeps_the_snapshot(order_flow):
    flow = order_flow
    records = flow["menu_records"]
    records[0]["original_price"] = 20
    records[0]["discount_fraction"] = 0
    flow["paths"]["menu_items"].write_text(json.dumps(records))
    preview = flow["service"].preview(flow["customer"])
    assert preview["total_price"] == 47.79  # 40 + 12% tax + 2.99 delivery.
    order = flow["service"].create_order(flow["customer"])
    records[0]["name"] = "Changed menu name"
    records[0]["original_price"] = 90
    flow["paths"]["menu_items"].write_text(json.dumps(records))
    stored = flow["orders"].get_by_id(order.order_id)
    assert stored["items"][0]["unit_price"] == 20.00
    assert stored["items"][0]["name"] == "Margherita Pizza"


def test_saved_order_records_the_restaurant_address_and_price_breakdown(order_flow):
    f = order_flow
    restaurant = json.loads(f["paths"]["restaurants"].read_text())[0]
    preview = f["service"].preview(f["customer"])
    order = f["service"].create_order(f["customer"])
    stored = f["orders"].get_by_id(order.order_id)

    assert stored["restaurant_name"] == restaurant["name"]
    assert stored["delivery_address"] == "1 Main Street"
    for field in ["subtotal", "tax", "delivery_fee", "total_price"]:
        assert stored[field] == preview[field]
    assert round(stored["subtotal"] + stored["tax"] + stored["delivery_fee"], 2) == stored["total_price"]


@pytest.mark.parametrize(("case", "exception"), [
    ("inactive", InvalidCheckout), ("empty", InvalidCheckout), ("missing_cart", InvalidCheckout),
    ("missing_restaurant", InvalidCheckout), ("missing_item", MenuItemNotFoundError),
    ("wrong_restaurant", MenuItemNotFoundError), ("unavailable", MenuItemUnavailableError),
    ("quantity", InvalidCheckout), ("minimum", InvalidCheckout),
])
def test_invalid_checkout_keeps_the_cart_and_saves_no_order(order_flow, case, exception):
    f = order_flow
    cart = f["cart"]
    if case == "inactive":
        f["customer"].active = False
    elif case == "empty":
        cart.items = []
        f["carts"].save(cart)
    elif case == "missing_cart":
        cart.status = "closed"
        f["carts"].save(cart)
    elif case == "missing_restaurant":
        f["paths"]["restaurants"].write_text("[]")
    elif case == "missing_item":
        f["paths"]["menu_items"].write_text("[]")
    elif case == "wrong_restaurant":
        records = f["menu_records"]
        records[0]["restaurant_id"] = records[1]["restaurant_id"]
        f["paths"]["menu_items"].write_text(json.dumps(records))
    elif case == "unavailable":
        records = f["menu_records"]
        records[0]["available"] = False
        f["paths"]["menu_items"].write_text(json.dumps(records))
    elif case == "quantity":
        cart.items[0].quantity = 0
        # Deliberately corrupt the in-memory cart to test service validation.
        f["service"].cart_repository.get_active = lambda email: cart
    elif case == "minimum":
        records = json.loads(f["paths"]["restaurants"].read_text())
        records[0]["order_min_allowed_to_deliver"] = 100
        f["paths"]["restaurants"].write_text(json.dumps(records))
    before = f["paths"]["carts"].read_bytes()
    with pytest.raises(exception):
        f["service"].create_order(f["customer"])
    assert f["paths"]["carts"].read_bytes() == before
    assert f["orders"].load_orders() == []


def test_failed_order_write_preserves_cart_and_existing_order_file(order_flow, monkeypatch):
    f = order_flow
    before = f["paths"]["carts"].read_bytes()

    def fail(records):
        raise OSError("Disk full")

    monkeypatch.setattr(f["service"].order_repository, "save_orders", fail)
    with pytest.raises(OrderSaveFailed):
        f["service"].create_order(f["customer"])
    assert f["paths"]["carts"].read_bytes() == before
    assert f["orders"].load_orders() == []


def test_concurrent_checkout_saves_one_order_for_the_cart(order_flow):
    from concurrent.futures import ThreadPoolExecutor

    f = order_flow

    def checkout():
        try:
            return f["service"].create_order(f["customer"])
        except InvalidCheckout:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        orders = list(pool.map(lambda _: checkout(), range(2)))

    assert sum(order is not None for order in orders) == 1
    assert len(f["orders"].load_orders()) == 1


def test_checkout_uses_the_shared_half_up_rounding(order_flow):
    f = order_flow
    records = f["menu_records"]
    records[0]["original_price"] = 2.25
    records[0]["discount_fraction"] = 0.5
    f["paths"]["menu_items"].write_text(json.dumps(records))
    restaurants = json.loads(f["paths"]["restaurants"].read_text())
    restaurants[0]["order_min_allowed_to_deliver"] = 0
    f["paths"]["restaurants"].write_text(json.dumps(restaurants))
    preview = f["service"].preview(f["customer"])
    assert preview["items"][0].unit_price == 1.13
    assert preview["total_price"] == 5.52
