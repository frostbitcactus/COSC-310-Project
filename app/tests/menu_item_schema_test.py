from pathlib import Path

import pytest
from pydantic import ValidationError

from app.schemas.menu_item import MenuItemWriting


@pytest.fixture
def valid_item():
    return {
        "name": "Margherita Pizza",
        "menu_category": "Pizza",
        "original_price": 18.50,
        "description": "Tomato, mozzarella, and basil",
        "picture_path": "images/placeholder.png",
    }


def test_create_accepts_valid_item_and_defaults(valid_item):
    item = MenuItemWriting(**valid_item)

    assert item.name == "Margherita Pizza"
    assert item.original_price == 18.50
    assert item.picture_path == Path("images/placeholder.png")
    assert item.discount_fraction == 0
    assert item.available is True


@pytest.mark.parametrize("discount", [0, 0.25, 1])
def test_create_accepts_discount_boundaries(valid_item, discount):
    item = MenuItemWriting(**{**valid_item, "discount_fraction": discount})

    assert item.discount_fraction == discount


def test_create_accepts_free_unavailable_item(valid_item):
    item = MenuItemWriting(**{**valid_item, "original_price": 0, "available": False})

    assert item.original_price == 0
    assert item.available is False


@pytest.mark.parametrize(
    "field,value",
    [
        ("name", "   "),
        ("menu_category", ""),
        ("original_price", -0.01),
        ("original_price", "not a number"),
        ("original_price", float("inf")),
        ("discount_fraction", -0.01),
        ("discount_fraction", 1.01),
        ("discount_fraction", float("nan")),
        ("available", "not a boolean"),
    ],
)
def test_create_rejects_invalid_values(valid_item, field, value):
    with pytest.raises(ValidationError) as error:
        MenuItemWriting(**{**valid_item, field: value})

    assert error.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    "field", ["name", "menu_category", "original_price", "description", "picture_path"]
)
def test_create_requires_input_fields(valid_item, field):
    del valid_item[field]

    with pytest.raises(ValidationError) as error:
        MenuItemWriting(**valid_item)

    assert error.value.errors()[0]["type"] == "missing"


@pytest.mark.parametrize("field", ["id", "restaurant_id", "discounted_price", "is_discounted"])
def test_create_rejects_server_controlled_fields(valid_item, field):
    with pytest.raises(ValidationError) as error:
        MenuItemWriting(**{**valid_item, field: "client supplied"})

    assert error.value.errors()[0]["type"] == "extra_forbidden"


@pytest.mark.parametrize("price", [4, 4.2, 4.23, 0.01, 0.29, 1.01])
def test_create_accepts_prices_up_to_two_decimal_places(valid_item, price):
    item = MenuItemWriting(**{**valid_item, "original_price": price})

    assert item.original_price == price


@pytest.mark.parametrize(
    "price,expected",
    [(4.2315, 4.23), (4.236, 4.24), (0.001, 0.0), ("4.2315", 4.23)],
)
def test_create_rounds_prices_to_two_decimal_places(valid_item, price, expected):
    item = MenuItemWriting(**{**valid_item, "original_price": price})

    assert item.original_price == expected


def test_create_preserves_spaces_inside_name(valid_item):
    item = MenuItemWriting(**{**valid_item, "name": "  Pepperoni Pizza  "})

    assert item.name == "Pepperoni Pizza"


def test_create_allows_more_decimal_places_in_discount(valid_item):
    item = MenuItemWriting(**{**valid_item, "discount_fraction": 0.2315})

    assert item.discount_fraction == 0.2315
