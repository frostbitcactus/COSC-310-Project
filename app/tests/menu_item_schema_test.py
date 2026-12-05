import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.schemas.menu_item import MenuItem, MenuItemReading, MenuItemWriting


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


@pytest.mark.parametrize(
    "item_id",
    [
        "rest-8bad2fa32f89415",
        "menu-8bad2fa32f8941",
        "menu-8bad2fa32f894155",
        "menu-8BAD2FA32F89415",
        "xmenu-8bad2fa32f89415",
        "menu-8bad2fa32f89415/x",
        "item-1",
    ],
)
def test_stored_item_rejects_invalid_id(menu_item_record, item_id):
    with pytest.raises(ValidationError) as error:
        MenuItem(**{**menu_item_record, "id": item_id})

    assert error.value.errors()[0]["type"] == "string_pattern_mismatch"
    assert error.value.errors()[0]["loc"] == ("id",)


@pytest.mark.parametrize(
    "restaurant_id",
    [
        "menu-69dccb8159c94eb",
        "rest-69dccb8159c94e",
        "rest-69DCCB8159C94EB",
        "rest-001",
    ],
)
def test_stored_item_rejects_invalid_restaurant_id(menu_item_record, restaurant_id):
    with pytest.raises(ValidationError) as error:
        MenuItem(**{**menu_item_record, "restaurant_id": restaurant_id})

    assert error.value.errors()[0]["type"] == "string_pattern_mismatch"
    assert error.value.errors()[0]["loc"] == ("restaurant_id",)


def test_stored_item_strips_whitespace_around_ids(menu_item_record):
    item = MenuItem(
        **{**menu_item_record, "id": " menu-8bad2fa32f89415 ", "restaurant_id": "rest-69dccb8159c94eb "}
    )

    assert item.id == "menu-8bad2fa32f89415"
    assert item.restaurant_id == "rest-69dccb8159c94eb"


def test_stored_item_accepts_example_records(menu_item_records):
    items = [MenuItem(**record) for record in menu_item_records]

    assert [item.id for item in items] == ["menu-8bad2fa32f89415", "menu-ac06ed8937a24f5"]
    assert items[0].restaurant_id == "rest-69dccb8159c94eb"
    assert items[0].picture_path == Path("images/placeholder.png")


@pytest.mark.parametrize("field", ["id", "restaurant_id"])
def test_stored_item_requires_server_assigned_fields(menu_item_record, field):
    del menu_item_record[field]

    with pytest.raises(ValidationError) as error:
        MenuItem(**menu_item_record)

    assert error.value.errors()[0]["type"] == "missing"
    assert error.value.errors()[0]["loc"] == (field,)


def test_stored_item_ignores_extra_fields(menu_item_record):
    item = MenuItem(**{**menu_item_record, "legacy_field": "old value"})

    assert "legacy_field" not in item.model_dump()


def test_stored_item_applies_defaults(menu_item_record):
    del menu_item_record["discount_fraction"]
    del menu_item_record["available"]

    item = MenuItem(**menu_item_record)

    assert item.discount_fraction == 0.0
    assert isinstance(item.discount_fraction, float)
    assert item.available is True


@pytest.mark.parametrize(
    "field,value",
    [
        ("name", "   "),
        ("menu_category", ""),
        ("original_price", -0.01),
        ("original_price", float("inf")),
        ("discount_fraction", 1.01),
    ],
)
def test_stored_item_inherits_writing_rules(menu_item_record, field, value):
    with pytest.raises(ValidationError) as error:
        MenuItem(**{**menu_item_record, field: value})

    assert error.value.errors()[0]["loc"] == (field,)


def test_stored_item_survives_json_round_trip(menu_item_record):
    item = MenuItem(**menu_item_record)

    saved = json.loads(json.dumps(item.model_dump(mode="json")))

    assert Path(saved["picture_path"]) == Path("images/placeholder.png")
    assert MenuItem(**saved) == item


def test_reading_includes_calculated_fields(menu_item_record):
    item = MenuItemReading(**menu_item_record, discounted_price=12.95, is_discounted=True)

    assert item.id == "menu-8bad2fa32f89415"
    assert item.original_price == 18.50
    assert item.discounted_price == 12.95
    assert item.is_discounted is True


@pytest.mark.parametrize("field", ["discounted_price", "is_discounted"])
def test_reading_requires_calculated_fields(menu_item_record, field):
    calculated = {"discounted_price": 12.95, "is_discounted": True}
    del calculated[field]

    with pytest.raises(ValidationError) as error:
        MenuItemReading(**menu_item_record, **calculated)

    assert error.value.errors()[0]["type"] == "missing"
    assert error.value.errors()[0]["loc"] == (field,)


def test_reading_rejects_negative_discounted_price(menu_item_record):
    with pytest.raises(ValidationError) as error:
        MenuItemReading(**menu_item_record, discounted_price=-1, is_discounted=True)

    assert error.value.errors()[0]["loc"] == ("discounted_price",)


def test_reading_can_be_built_from_stored_item(menu_item_record):
    stored = MenuItem(**menu_item_record)

    item = MenuItemReading(**stored.model_dump(), discounted_price=12.95, is_discounted=True)

    assert item.model_dump(exclude={"discounted_price", "is_discounted"}) == stored.model_dump()


@pytest.mark.parametrize("model", [MenuItemWriting, MenuItem, MenuItemReading])
@pytest.mark.parametrize("picture_path", ["images/pizza.png", r"images\pizza.png", Path("images/pizza.png")])
def test_picture_path_json_is_portable_without_changing_python_values(valid_item, model, picture_path):
    fields = {**valid_item, "picture_path": picture_path}
    if model is not MenuItemWriting:
        fields.update(id="menu-0123456789abcde", restaurant_id="rest-0123456789abcde")
    if model is MenuItemReading:
        fields.update(discounted_price=18.5, is_discounted=False)
    item = model(**fields)
    assert isinstance(item.picture_path, Path)
    assert item.model_dump()["picture_path"] == Path(picture_path)
    assert item.model_dump(mode="json")["picture_path"] == "images/pizza.png"
    assert json.loads(item.model_dump_json())["picture_path"] == "images/pizza.png"
