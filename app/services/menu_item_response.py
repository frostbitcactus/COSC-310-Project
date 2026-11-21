from decimal import Decimal, ROUND_HALF_UP
from app.schemas.menu_item import MenuItemReading


def to_menu_item_reading(item: dict) -> MenuItemReading:
    discounted_price = float(effective_menu_price(item["original_price"], item["discount_fraction"]))
    return MenuItemReading(
        **item, discounted_price=discounted_price, is_discounted=item["discount_fraction"] > 0
    )


def effective_menu_price(original_price, discount_fraction) -> Decimal:
    price = Decimal(str(original_price)) * (Decimal("1") - Decimal(str(discount_fraction)))
    return price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
