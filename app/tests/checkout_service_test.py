from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.services.checkout_service import CheckoutCart, CheckoutCustomer, CheckoutService, InvalidCheckout

RESTAURANT_ID = "rest-0123456789abcde"
ITEM_ID = "menu-0123456789abcde"
EMAIL = "customer@example.test"


@pytest.fixture
def dependencies():
    return {
        "customer": CheckoutCustomer("customer-1", True),
        "cart": CheckoutCart("cart-1", "customer-1", RESTAURANT_ID, {ITEM_ID: 2}),
        "restaurant": SimpleNamespace(id=RESTAURANT_ID, delivery_fee=2.50, order_min_allowed_to_deliver=15),
        "item": SimpleNamespace(
            id=ITEM_ID, restaurant_id=RESTAURANT_ID, discounted_price=10.00, available=True, name="Cheese Pizza",
        ),
    }


@pytest.fixture
def service(dependencies):
    def calculate_totals(items, fee):
        subtotal = sum((price * quantity for price, quantity in items), Decimal("0"))
        return subtotal, subtotal + fee

    return CheckoutService(
        get_customer=lambda email: dependencies["customer"],
        get_cart=lambda email: dependencies["cart"],
        get_restaurant=lambda restaurant_id: dependencies["restaurant"],
        get_orderable_item=lambda restaurant_id, item_id: dependencies["item"],
        calculate_totals=calculate_totals,
    )


def test_checkout_uses_current_price_and_shared_totals(service, dependencies):
    first = service.validate_checkout(EMAIL, "cart-1")
    dependencies["item"].discounted_price = 12.75
    second = service.validate_checkout(EMAIL, "cart-1")

    assert first.items[0].unit_price == 10.00
    assert first.total == Decimal("22.50")
    assert second.items[0].unit_price == 12.75
    assert second.items[0].quantity == 2
    assert second.total == Decimal("28.00")


@pytest.mark.parametrize(("key", "replacement", "message"), [
    ("customer", None, "active customer"),
    ("customer", CheckoutCustomer("customer-1", False), "active customer"),
    ("cart", None, "Active cart"),
    ("cart", CheckoutCart("cart-1", "another-customer", RESTAURANT_ID, {ITEM_ID: 2}), "Active cart"),
    ("cart", CheckoutCart("cart-1", "customer-1", RESTAURANT_ID, {}), "empty"),
    ("cart", CheckoutCart("cart-1", "customer-1", RESTAURANT_ID, {ITEM_ID: 0}), "positive integers"),
    ("cart", CheckoutCart("cart-1", "customer-1", RESTAURANT_ID, {ITEM_ID: True}), "positive integers"),
    ("restaurant", None, "restaurant not found"),
    ("item", None, "item not found"),
])
def test_checkout_rejects_invalid_dependencies(service, dependencies, key, replacement, message):
    dependencies[key] = replacement

    with pytest.raises(InvalidCheckout, match=message):
        service.validate_checkout(EMAIL, "cart-1")


def test_checkout_rejects_item_from_another_restaurant(service, dependencies):
    dependencies["item"].restaurant_id = "rest-fffffffffffffff"
    with pytest.raises(InvalidCheckout, match="item not found"):
        service.validate_checkout(EMAIL, "cart-1")


def test_checkout_rechecks_availability(service, dependencies):
    service.validate_checkout(EMAIL, "cart-1")
    dependencies["item"].available = False
    with pytest.raises(InvalidCheckout, match="unavailable"):
        service.validate_checkout(EMAIL, "cart-1")


def test_delivery_minimum_excludes_the_fee(service, dependencies):
    dependencies["restaurant"].order_min_allowed_to_deliver = 22
    with pytest.raises(InvalidCheckout, match="delivery minimum"):
        service.validate_checkout(EMAIL, "cart-1")
