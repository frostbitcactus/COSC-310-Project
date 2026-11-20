from dataclasses import dataclass
from decimal import Decimal

from app.schemas.menu_item import MenuItemReading
from app.schemas.order_item import OrderItem
from app.services.cart_pricing import calculate_subtotal, calculate_total, effective_price


@dataclass(frozen=True)
class OrderSnapshot:
    items: list[OrderItem]
    subtotal: Decimal
    total: Decimal


def snapshot_order(
    current_items: list[tuple[MenuItemReading, int]],
    delivery_fee: Decimal,
) -> OrderSnapshot:
    items = []
    pricing_lines = []
    for item, quantity in current_items:
        unit_price = effective_price(item.original_price, item.discount_fraction)
        items.append(OrderItem(
            item_id=item.id, name=item.name, quantity=quantity, unit_price=float(unit_price),
        ))
        pricing_lines.append({
            "original_price": item.original_price,
            "discount_fraction": item.discount_fraction,
            "quantity": quantity,
        })

    subtotal = calculate_subtotal(pricing_lines)
    return OrderSnapshot(items, subtotal, calculate_total(subtotal, delivery_fee))
