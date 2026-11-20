from app.schemas.cart import CartResponse, CartResponseLine, CartStored
from app.services.cart_pricing import (
    calculate_subtotal,
    calculate_tax,
    calculate_total,
    effective_price,
    line_total,
    money,
)


class CartResponseService:
    def __init__(self, menu_item_repository, restaurant_repository):
        self.menu_item_repository = menu_item_repository
        self.restaurant_repository = restaurant_repository

    def build(self, cart: CartStored) -> CartResponse:
        lines = []
        subtotal_lines = []

        for stored_line in cart.items:
            item = self.menu_item_repository.get_by_id(
                stored_line.menu_item_id,
                cart.restaurant_id,
            )
            if item is None:
                continue

            effective = effective_price(item.original_price, item.discount_fraction)
            total = line_total(
                item.original_price,
                item.discount_fraction,
                stored_line.quantity,
            )
            lines.append(
                CartResponseLine(
                    item_id=item.id,
                    name=item.name,
                    quantity=stored_line.quantity,
                    effective_price=str(effective),
                    line_total=str(total),
                    available=item.available,
                )
            )
            subtotal_lines.append(total)

        subtotal = calculate_subtotal(subtotal_lines)
        tax = calculate_tax(subtotal)
        restaurant = (
            self.restaurant_repository.get_by_id(cart.restaurant_id)
            if cart.restaurant_id
            else None
        )
        delivery_fee = money(restaurant.delivery_fee) if restaurant else money(0)
        return CartResponse(
            cart_id=cart.id,
            restaurant_id=cart.restaurant_id,
            items=lines,
            subtotal=str(subtotal),
            tax=str(tax),
            delivery_fee=str(delivery_fee),
            total=str(calculate_total(subtotal, tax, delivery_fee)),
        )
