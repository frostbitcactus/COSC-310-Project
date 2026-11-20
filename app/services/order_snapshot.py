from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal

from app.schemas.menu_item import MenuItemReading
from app.schemas.order_item import OrderItem

CalculateTotals = Callable[[list[tuple[Decimal, int]], Decimal], tuple[Decimal, Decimal]]


@dataclass(frozen=True)
class OrderSnapshot:
    items: list[OrderItem]
    subtotal: Decimal
    total: Decimal


def snapshot_order(
    current_items: list[tuple[MenuItemReading, int]],
    delivery_fee: Decimal,
    calculate_totals: CalculateTotals,
) -> OrderSnapshot:
    """Copy validated items and use the cart's calculation for the totals."""
    items = []
    priced_quantities = []
    for item, quantity in current_items:
        unit_price = Decimal(str(item.discounted_price))
        items.append(OrderItem(item_id=item.id, name=item.name, quantity=quantity, unit_price=float(unit_price)))
        priced_quantities.append((unit_price, quantity))

    subtotal, total = calculate_totals(priced_quantities, delivery_fee)
    return OrderSnapshot(items, subtotal, total)
