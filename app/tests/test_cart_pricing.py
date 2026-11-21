
from app.services.cart_pricing import (
    money,
    effective_price,
    line_total,
    calculate_subtotal,
    calculate_tax,
    calculate_total,
)


def test_money_rounds_to_two_decimals():
    assert money(10.125) == 10.12


def test_money_returns_float():
    assert isinstance(money(10.50), float)


def test_effective_price_with_discount():
    result = effective_price(20.00, 0.25)
    assert result == 15.00


def test_effective_price_matches_menu_rounding():
    result = effective_price(0.625, 0)
    assert result == round(0.625, 2)
    assert result == 0.62


def test_line_total_with_multiple_quantity():
    result = line_total(10.00, 0.10, 3)
    assert result == 27.00


def test_subtotal_with_multiple_items():
    items = [
        {"original_price": 10.00, "discount_fraction": 0.00, "quantity": 2},
        {"original_price": 20.00, "discount_fraction": 0.25, "quantity": 1},
    ]
    result = calculate_subtotal(items)
    assert result == 35.00


def test_tax_is_twelve_percent():
    result = calculate_tax(20.00)
    assert result == 2.40


def test_total_includes_tax_and_delivery_fee():
    result = calculate_total(20.00, 3.00)
    assert result == 25.40


def test_empty_cart_subtotal_is_zero():
    result = calculate_subtotal([])
    assert result == 0.00


def test_empty_cart_total_with_no_delivery_fee():
    result = calculate_total(0.00, 0.00)
    assert result == 0.00


def test_total_uses_restaurant_delivery_fee():
    subtotal = 20.00
    delivery_fee = 2.99
    result = calculate_total(subtotal, delivery_fee)
    assert result == 25.39
