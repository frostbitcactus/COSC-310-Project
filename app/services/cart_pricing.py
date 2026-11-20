from decimal import Decimal, ROUND_HALF_UP


CENT = Decimal("0.01")
TAX_RATE = Decimal("0.12")


def money(value) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def effective_price(original_price, discount_fraction) -> Decimal:
    return money(
        money(original_price) * (Decimal("1") - Decimal(str(discount_fraction)))
    )


def line_total(original_price, discount_fraction, quantity) -> Decimal:
    return money(effective_price(original_price, discount_fraction) * quantity)


def calculate_subtotal(lines) -> Decimal:
    return money(sum((money(line) for line in lines), Decimal("0")))


def calculate_tax(subtotal) -> Decimal:
    return money(money(subtotal) * TAX_RATE)


def calculate_total(subtotal, tax, delivery_fee) -> Decimal:
    return money(money(subtotal) + money(tax) + money(delivery_fee))
