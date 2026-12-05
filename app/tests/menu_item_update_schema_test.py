from pathlib import Path

import pytest
from pydantic import ValidationError

from app.schemas.menu_item_update import MenuItemUpdating


def test_update_only_includes_supplied_fields():
    update = MenuItemUpdating(name="  Pepperoni Pizza  ", available=False)
    assert update.model_dump(exclude_unset=True) == {
        "name": "Pepperoni Pizza", "available": False,
    }


def test_empty_update_leaves_everything_unchanged():
    assert MenuItemUpdating().model_dump(exclude_unset=True) == {}


def test_update_keeps_zero_values_and_rounds_price():
    update = MenuItemUpdating(original_price=4.236, discount_fraction=0)
    assert update.original_price == 4.24
    assert update.model_dump(exclude_unset=True)["discount_fraction"] == 0
    assert MenuItemUpdating(original_price=0).original_price == 0


@pytest.mark.parametrize("picture_path", ["images/pizza.png", r"images\pizza.png", Path("images/pizza.png")])
def test_update_serializes_picture_path_for_json(picture_path):
    update = MenuItemUpdating(picture_path=picture_path)
    assert update.picture_path == Path(picture_path)
    saved = update.model_dump(mode="json", exclude_unset=True)
    assert set(saved) == {"picture_path"}
    assert Path(saved["picture_path"]) == Path("images/pizza.png")
    assert saved["picture_path"] == "images/pizza.png"
    assert update.model_dump()["picture_path"] == Path(picture_path)


@pytest.mark.parametrize("field", [
    "name", "menu_category", "original_price", "description",
    "discount_fraction", "picture_path", "available",
])
def test_update_rejects_explicit_null(field):
    with pytest.raises(ValidationError):
        MenuItemUpdating(**{field: None})


@pytest.mark.parametrize("field,value", [
    ("name", " "), ("menu_category", ""), ("original_price", -1),
    ("original_price", float("inf")), ("discount_fraction", -0.1),
    ("discount_fraction", 1.1), ("discount_fraction", float("nan")),
    ("available", "sometimes"), ("id", "changed"),
    ("restaurant_id", "another-restaurant"), ("discounted_price", 2),
    ("is_discounted", True),
])
def test_update_rejects_invalid_or_protected_fields(field, value):
    with pytest.raises(ValidationError):
        MenuItemUpdating(**{field: value})



def test_json_update_keeps_omitted_picture_path_unset():
    update = MenuItemUpdating(name="Pizza")
    assert update.model_dump(mode="json", exclude_unset=True) == {"name": "Pizza"}
    assert update.model_dump(mode="json")["picture_path"] is None
