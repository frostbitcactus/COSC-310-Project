from decimal import Decimal

from app.schemas.menu_item import MenuItemReading
from app.services.order_snapshot import snapshot_order


def test_snapshot_keeps_the_purchase_details_after_menu_changes():
    menu_item = MenuItemReading(
        id="menu-0123456789abcde",
        restaurant_id="rest-0123456789abcde",
        name="Cheese Pizza",
        menu_category="Pizza",
        original_price=15.0,
        discounted_price=12.0,
        is_discounted=True,
        description="Cheese and tomato",
        picture_path="pizza.png",
    )

    def calculate_totals(items, fee):
        assert items == [(Decimal("12.00"), 2)]
        assert fee == Decimal("2.50")
        return Decimal("24.00"), Decimal("26.50")

    snapshot = snapshot_order([(menu_item, 2)], Decimal("2.50"), calculate_totals)
    menu_item.name = "New Cheese Pizza"
    menu_item.discounted_price = 14.0

    assert snapshot.items[0].model_dump() == {
        "item_id": "menu-0123456789abcde",
        "name": "Cheese Pizza",
        "quantity": 2,
        "unit_price": 12.0,
    }
    assert snapshot.total == Decimal("26.50")
