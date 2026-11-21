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
        unit_price = Decimal(str(effective_price(item.original_price, item.discount_fraction))).quantize(Decimal("0.01"))
        items.append(OrderItem(
            item_id=item.id, name=item.name, quantity=quantity, unit_price=unit_price,
        ))
        pricing_lines.append({
            "original_price": item.original_price,
            "discount_fraction": item.discount_fraction,
            "quantity": quantity,
        })

    subtotal = Decimal(str(calculate_subtotal(pricing_lines))).quantize(Decimal("0.01"))
    total = Decimal(str(calculate_total(subtotal, delivery_fee))).quantize(Decimal("0.01"))
    return OrderSnapshot(items, subtotal, total)
