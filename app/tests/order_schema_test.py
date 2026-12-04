
import pytest
from pydantic import ValidationError

from app.schemas.order import Order
from app.schemas.order_item import OrderItem


@pytest.fixture
def order_data():
    return {
        "order_id": "order-0123456789abcde",
        "customer_id": "customer-1",
        "restaurant_id": "rest-0123456789abcde",
        "creation_time": "2026-11-09T18:00:00Z",
        "total_price": 29.87,
        "restaurant_name": "Mama Rosa's Pizza",
        "delivery_address": "1 Main Street",
        "subtotal": 24.00,
        "tax": 2.88,
        "delivery_fee": 2.99,
        "items": [
            {
                "name": "Cheese Pizza",
                "item_id": "menu-0123456789abcde",
                "quantity": 2,
                "unit_price": 12.00,
            }
        ],
    }


def test_valid_order_defaults_to_placed(order_data):
    order = Order(**order_data)

    assert order.order_status == "placed"
    assert len(order.items) == 1
    assert isinstance(order.items[0], OrderItem)
    assert order.items[0].name == "Cheese Pizza"
    assert order.items[0].quantity == 2
    assert order.items[0].unit_price == 12.00


SNAPSHOT_FIELDS = ["restaurant_name", "delivery_address", "subtotal", "tax", "delivery_fee"]


def test_order_saved_before_the_snapshot_fields_loads_with_them_empty(order_data):
    for field in SNAPSHOT_FIELDS:
        del order_data[field]

    order = Order(**order_data)

    assert all(getattr(order, field) is None for field in SNAPSHOT_FIELDS)
    assert Order.model_validate(order.model_dump(mode="json")) == order


def test_order_keeps_the_purchase_snapshot_fields(order_data):
    saved = Order(**order_data).model_dump(mode="json")

    assert saved["restaurant_name"] == "Mama Rosa's Pizza"
    assert saved["delivery_address"] == "1 Main Street"
    assert (saved["subtotal"], saved["tax"], saved["delivery_fee"]) == (24.00, 2.88, 2.99)
    assert Order.model_validate(saved) == Order(**order_data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("order_id", "order-1"),
        ("restaurant_id", "bad-id"),
        ("creation_time", "not-a-date"),
        ("total_price", -1),
        ("order_status", "unknown"),
        ("items", []),
        ("restaurant_name", ""),
        ("delivery_address", ""),
        ("subtotal", -1),
        ("tax", float("inf")),
        ("delivery_fee", -0.01),
    ],
)
def test_order_rejects_invalid_fields(order_data, field, value):
    order_data[field] = value

    with pytest.raises(ValidationError) as error:
        Order(**order_data)

    assert error.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("item_id", "bad-id"),
        ("quantity", 0),
        ("unit_price", -1),
    ],
)
def test_order_item_rejects_invalid_fields(order_data, field, value):
    item_data = order_data["items"][0]
    item_data[field] = value

    with pytest.raises(ValidationError) as error:
        OrderItem(**item_data)

    assert error.value.errors()[0]["loc"] == (field,)


def test_order_prices_are_float_numbers_in_json(order_data):
    order_data["total_price"] = "0.30"
    order_data["items"][0]["unit_price"] = "0.10"
    order = Order(**order_data)

    assert isinstance(order.total_price, float)
    assert isinstance(order.items[0].unit_price, float)
    assert order.items[0].unit_price * 3 == pytest.approx(order.total_price)
    saved = order.model_dump(mode="json")
    assert saved["total_price"] == 0.30
    assert saved["items"][0]["unit_price"] == 0.10
    assert Order.model_validate(saved) == order
