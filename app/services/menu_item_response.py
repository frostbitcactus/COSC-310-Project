from app.schemas.menu_item import MenuItemReading


def to_menu_item_reading(item: dict) -> MenuItemReading:
    discounted_price = round(item["original_price"] * (1 - item["discount_fraction"]), 2)
    return MenuItemReading(
        **item,
        discounted_price=discounted_price,
        is_discounted=item["discount_fraction"] > 0,
    )
