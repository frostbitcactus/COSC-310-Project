import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.schemas.menu_item import MenuItem, MenuItemReading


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

    assert saved["picture_path"] == "images/placeholder.png"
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
