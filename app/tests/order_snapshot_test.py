
from app.schemas.menu_item import MenuItemReading
from app.services.order_snapshot import snapshot_order


def test_snapshot_keeps_the_purchase_details_after_menu_changes():
    menu_item = MenuItemReading(
        id="menu-0123456789abcde",
        restaurant_id="rest-0123456789abcde",
        name="Cheese Pizza",
        menu_category="Pizza",
        original_price=15.0,
        discount_fraction=0.2,
        discounted_price=12.0,
        is_discounted=True,
        description="Cheese and tomato",
        picture_path="pizza.png",
    )

    snapshot = snapshot_order([(menu_item, 2)], 2.50)
    menu_item.name = "New Cheese Pizza"
    menu_item.discounted_price = 14.0

    assert snapshot.items[0].model_dump() == {
        "item_id": "menu-0123456789abcde",
        "name": "Cheese Pizza",
        "quantity": 2,
        "unit_price": 12.0,
    }
    assert snapshot.total == 29.38


def test_snapshot_breaks_the_total_into_subtotal_tax_and_delivery_fee():
    item = MenuItemReading(
        id="menu-0123456789abcde", restaurant_id="rest-0123456789abcde",
        name="Cheese Pizza", menu_category="Pizza", original_price=15.0,
        discount_fraction=0.2, discounted_price=12.0, is_discounted=True,
        description="Cheese and tomato", picture_path="pizza.png",
    )

    snapshot = snapshot_order([(item, 2)], 2.50)

    assert (snapshot.subtotal, snapshot.tax, snapshot.delivery_fee) == (24.00, 2.88, 2.50)
    assert round(snapshot.subtotal + snapshot.tax + snapshot.delivery_fee, 2) == snapshot.total


def test_snapshot_returns_float_amounts_with_shared_pricing(monkeypatch):
    from app.services import order_snapshot

    item = MenuItemReading(
        id="menu-0123456789abcde", restaurant_id="rest-0123456789abcde",
        name="Cheese Pizza", menu_category="Pizza", original_price=12.95,
        discount_fraction=0, discounted_price=12.95, is_discounted=False,
        description="Cheese and tomato", picture_path="pizza.png",
    )
    monkeypatch.setattr(order_snapshot, "calculate_subtotal", lambda lines: 25.9)
    monkeypatch.setattr(order_snapshot, "calculate_total", lambda subtotal, fee: 32.0)
    snapshot = snapshot_order([(item, 2)], 2.99)

    assert isinstance(snapshot.subtotal, float)
    assert isinstance(snapshot.total, float)
    assert snapshot.subtotal == 25.90
    assert snapshot.total == 32.00
    assert snapshot.items[0].model_dump(mode="json")["unit_price"] == 12.95
