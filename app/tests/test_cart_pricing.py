from app.services.cart_pricing import (
    calculate_subtotal,
    calculate_tax,
    calculate_total,
    effective_price,
    line_total,
)


def test_effective_price_and_line_total_use_currency_rounding():
    assert str(effective_price("18.50", "0.30")) == "12.95"
    assert str(line_total("18.50", "0.30", 3)) == "38.85"


def test_subtotal_tax_and_total_are_authoritative():
    subtotal = calculate_subtotal([
        {"line_total": "12.95"},
        {"line_total": "38.85"},
    ])
    tax = calculate_tax(subtotal)

    assert str(subtotal) == "51.80"
    assert str(tax) == "6.22"
    assert str(calculate_total(subtotal, tax, "3.00")) == "61.02"


def test_empty_cart_has_zero_totals():
    assert str(calculate_subtotal([])) == "0.00"
