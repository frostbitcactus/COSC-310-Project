from dataclasses import dataclass

from app.schemas.menu_item import MenuItemReading
from app.schemas.order_item import OrderItem
from app.services.cart_pricing import calculate_subtotal, calculate_tax, calculate_total, effective_price, money


@dataclass(frozen=True)
class OrderSnapshot:
    items: list[OrderItem]
    subtotal: float
    tax: float
    delivery_fee: float
    total: float


def snapshot_order(
    current_items: list[tuple[MenuItemReading, int]],
    delivery_fee: float,
) -> OrderSnapshot:
    items = []
    pricing_lines = []
    for item, quantity in current_items:
        unit_price = float(effective_price(item.original_price, item.discount_fraction))
        items.append(OrderItem(
            item_id=item.id, name=item.name, quantity=quantity, unit_price=unit_price,
        ))
        pricing_lines.append({
            "original_price": item.original_price,
            "discount_fraction": item.discount_fraction,
            "quantity": quantity,
        })

    subtotal = float(calculate_subtotal(pricing_lines))
    tax = float(calculate_tax(subtotal))
    total = float(calculate_total(subtotal, delivery_fee))
    return OrderSnapshot(items, subtotal, tax, money(delivery_fee), total)
