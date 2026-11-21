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

    def __init__(self, menu_item_reader, restaurant_reader):
        self.menu_item_reader = menu_item_reader
        self.restaurant_reader = restaurant_reader

    def build(self, cart: CartStored) -> CartResponse:
        response_lines = []
        total_lines = []
        for stored_line in cart.items:
            item = self.menu_item_reader.get_by_id(stored_line.menu_item_id, cart.restaurant_id)
            if item is None:
                continue
            effective = effective_price(item.original_price, item.discount_fraction)
            line = line_total(item.original_price, item.discount_fraction, stored_line.quantity)
            response_lines.append(
                CartResponseLine(
                    item_id=item.id,
                    name=item.name,
                    quantity=stored_line.quantity,
                    effective_price=f"{effective:.2f}",
                    line_total=f"{line:.2f}",
                    available=item.available,
                )
            )
            total_lines.append(
                {
                    "original_price": item.original_price,
                    "discount_fraction": item.discount_fraction,
                    "quantity": stored_line.quantity,
                }
            )
        subtotal = calculate_subtotal(total_lines)
        tax = calculate_tax(subtotal)
        delivery_fee = money("0")
        if cart.restaurant_id:
            restaurant = self.restaurant_reader.get_by_id(cart.restaurant_id)
            if restaurant is not None:
                delivery_fee = money(restaurant.delivery_fee)
        total = calculate_total(subtotal, delivery_fee)
        return CartResponse(
            cart_id=cart.id,
            restaurant_id=cart.restaurant_id,
            items=response_lines,
            subtotal=f"{subtotal:.2f}",
            tax=f"{tax:.2f}",
            delivery_fee=f"{delivery_fee:.2f}",
            total=f"{total:.2f}",
        )
