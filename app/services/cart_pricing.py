from app.services.menu_item_response import effective_menu_price
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
TAX_RATE = Decimal("0.12")


def money(value) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def effective_price(original_price, discount_fraction) -> Decimal:
    return effective_menu_price(original_price, discount_fraction)


def line_total(original_price, discount_fraction, quantity) -> Decimal:
    price = effective_price(original_price, discount_fraction)
    return money(price * quantity)


def calculate_subtotal(items) -> Decimal:
    total = Decimal("0.00")
    for item in items:
        total += line_total(item["original_price"], item["discount_fraction"], item["quantity"])
    return money(total)


def calculate_tax(subtotal) -> Decimal:
    return money(Decimal(str(subtotal)) * TAX_RATE)


def calculate_total(subtotal, delivery_fee) -> Decimal:
    subtotal = money(subtotal)
    delivery_fee = money(delivery_fee)
    tax = calculate_tax(subtotal)
    return money(subtotal + tax + delivery_fee)
