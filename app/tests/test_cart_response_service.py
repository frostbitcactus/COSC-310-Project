from types import SimpleNamespace

from app.schemas.cart import CartStored, CartStoredLine
from app.services.cart_response_service import CartResponseService


class FakeMenuReader:
    def get_by_id(self, item_id, restaurant_id):
        if item_id == "menu-missing":
            return None
        return SimpleNamespace(
            id=item_id,
            name="Pizza",
            original_price=20,
            discount_fraction=0.25,
            available=True,
        )


class FakeRestaurantReader:
    def get_by_id(self, restaurant_id):
        return SimpleNamespace(delivery_fee=3)


def test_authoritative_cart_response_uses_current_prices_and_totals():
    cart = CartStored(
        id="cart-123",
        customer_email="customer@example.com",
        restaurant_id="rest-69dccb8159c94eb",
        items=[CartStoredLine(menu_item_id="menu-1", quantity=2)],
    )

    response = CartResponseService(
        FakeMenuReader(),
        FakeRestaurantReader(),
    ).build(cart)

    assert response.items[0].effective_price == "15.00"
    assert response.items[0].line_total == "30.00"
    assert response.subtotal == "30.00"
    assert response.tax == "3.60"
    assert response.delivery_fee == "3.00"
    assert response.total == "36.60"


def test_empty_cart_has_zero_totals():
    cart = CartStored(
        id="cart-123",
        customer_email="customer@example.com",
    )

    response = CartResponseService(
        FakeMenuReader(),
        FakeRestaurantReader(),
    ).build(cart)

    assert response.items == []
    assert response.subtotal == "0.00"
    assert response.tax == "0.00"
    assert response.delivery_fee == "0.00"
    assert response.total == "0.00"


def test_unavailable_item_is_flagged_and_missing_item_is_omitted():
    cart = CartStored(
        id="cart-123",
        customer_email="customer@example.com",
        restaurant_id="rest-69dccb8159c94eb",
        items=[
            CartStoredLine(menu_item_id="menu-missing", quantity=1),
            CartStoredLine(menu_item_id="menu-unavailable", quantity=2),
        ],
    )

    unavailable_reader = SimpleNamespace(
        get_by_id=lambda item_id, restaurant_id: (
            None
            if item_id == "menu-missing"
            else SimpleNamespace(
                id=item_id,
                name="Unavailable Pizza",
                original_price=10,
                discount_fraction=0,
                available=False,
            )
        )
    )

    response = CartResponseService(
        unavailable_reader,
        FakeRestaurantReader(),
    ).build(cart)

    assert len(response.items) == 1
    assert response.items[0].available is False
