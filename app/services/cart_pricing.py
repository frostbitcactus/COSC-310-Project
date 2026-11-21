from app.services.menu_item_response import effective_menu_price
TAX_RATE = 0.12


def money(value) -> float:
    return round(float(value), 2)


def effective_price(original_price, discount_fraction) -> float:
    return float(effective_menu_price(original_price, discount_fraction))

def line_total(original_price, discount_fraction, quantity) -> float:
    price = effective_price(original_price, discount_fraction)
    return money(price * quantity)


def calculate_subtotal(items) -> float:
    total = 0.0
    for item in items:
        total += line_total(
            item["original_price"],
            item["discount_fraction"],
            item["quantity"],
        )
    return money(total)


def calculate_tax(subtotal) -> float:
    return money(float(subtotal) * TAX_RATE)


def calculate_total(subtotal, delivery_fee) -> float:
    subtotal = money(subtotal)
    delivery_fee = money(delivery_fee)
    tax = calculate_tax(subtotal)
    return money(subtotal + tax + delivery_fee)
