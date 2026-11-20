from decimal import Decimal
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
        "total_price": 24.00,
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


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("order_id", "order-1"),
        ("restaurant_id", "bad-id"),
        ("creation_time", "not-a-date"),
        ("total_price", -1),
        ("order_status", "unknown"),
        ("items", []),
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
from decimal import Decimal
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
        "total_price": 24.00,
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


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("order_id", "order-1"),
        ("restaurant_id", "bad-id"),
        ("creation_time", "not-a-date"),
        ("total_price", -1),
        ("order_status", "unknown"),
        ("items", []),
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


def test_order_prices_keep_decimal_precision_in_json(order_data):
    order_data["total_price"] = "0.30"
    order_data["items"][0]["unit_price"] = "0.10"
    order = Order(**order_data)

    assert isinstance(order.total_price, Decimal)
    assert isinstance(order.items[0].unit_price, Decimal)
    assert order.items[0].unit_price * 3 == order.total_price
    saved = order.model_dump(mode="json")
    assert saved["total_price"] == "0.30"
    assert saved["items"][0]["unit_price"] == "0.10"
    assert Order.model_validate(saved) == order
