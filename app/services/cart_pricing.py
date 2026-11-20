from decimal import Decimal, ROUND_HALF_UP


TWELVE_PERCENT = Decimal("0.12")
CENT = Decimal("0.01")


def money(value) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def effective_price(original_price, discount_fraction) -> Decimal:
    original = money(original_price)
    discount = Decimal(str(discount_fraction))
    return money(original * (Decimal("1") - discount))


def line_total(original_price, discount_fraction, quantity) -> Decimal:
    return money(effective_price(original_price, discount_fraction) * quantity)


def calculate_subtotal(lines) -> Decimal:
    return money(sum((money(line["line_total"]) for line in lines), Decimal("0")))


def calculate_tax(subtotal) -> Decimal:
    return money(money(subtotal) * TWELVE_PERCENT)


def calculate_total(subtotal, tax, delivery_fee) -> Decimal:
    return money(money(subtotal) + money(tax) + money(delivery_fee))
