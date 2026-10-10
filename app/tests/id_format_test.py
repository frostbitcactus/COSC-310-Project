import pytest
from pydantic import ValidationError

from app.schemas.menu_item import MenuItem
from app.schemas.restaurant import RestaurantReading


@pytest.fixture
def restaurant_record() -> dict:
    return {
        "id": "rest-69dccb8159c94eb",
        "name": "Mama Rosa's Pizza",
        "cuisine": "Italian",
        "rating": 4.8,
        "review_count": 342,
        "delivery_time_min": 25,
        "delivery_time_max": 35,
        "delivery_fee": 2.99,
        "order_min_allowed_to_deliver": 15,
        "address": "901 Columbus Ave, San Francisco, CA 94133",
        "menu_categories": ["Pizza", "Pasta", "Dessert", "Starters"],
    }


INVALID_RESTAURANT_IDS = [
    "menu-69dccb8159c94eb",    # wrong prefix
    "rest-69dccb8159c94e",     # 14 hex characters
    "rest-69dccb8159c94ebb",   # 16 hex characters
    "rest-69DCCB8159C94EB",    # uppercase hex
    "rest-69dccb8159c94eg",    # non-hex character
    "xrest-69dccb8159c94eb",   # text before the ID
    "rest-69dccb8159c94eb/x",  # text after the ID
    "rest-001",
]

INVALID_MENU_ITEM_IDS = [
    "rest-8bad2fa32f89415",    # wrong prefix
    "menu-8bad2fa32f8941",     # 14 hex characters
    "menu-8bad2fa32f894155",   # 16 hex characters
    "menu-8BAD2FA32F89415",    # uppercase hex
    "xmenu-8bad2fa32f89415",   # text before the ID
    "item-1",
]


def test_restaurant_accepts_valid_id(restaurant_record):
    restaurant = RestaurantReading(**restaurant_record)

    assert restaurant.id == "rest-69dccb8159c94eb"


@pytest.mark.parametrize("restaurant_id", INVALID_RESTAURANT_IDS)
def test_restaurant_rejects_invalid_id(restaurant_record, restaurant_id):
    with pytest.raises(ValidationError) as error:
        RestaurantReading(**{**restaurant_record, "id": restaurant_id})

    assert error.value.errors()[0]["type"] == "string_pattern_mismatch"
    assert error.value.errors()[0]["loc"] == ("id",)


def test_menu_item_accepts_valid_ids(menu_item_record):
    item = MenuItem(**menu_item_record)

    assert item.id == "menu-8bad2fa32f89415"
    assert item.restaurant_id == "rest-69dccb8159c94eb"


@pytest.mark.parametrize("item_id", INVALID_MENU_ITEM_IDS)
def test_menu_item_rejects_invalid_id(menu_item_record, item_id):
    with pytest.raises(ValidationError) as error:
        MenuItem(**{**menu_item_record, "id": item_id})

    assert error.value.errors()[0]["type"] == "string_pattern_mismatch"
    assert error.value.errors()[0]["loc"] == ("id",)


def test_menu_item_strips_whitespace_around_ids(menu_item_record):
    item = MenuItem(
        **{**menu_item_record, "id": " menu-8bad2fa32f89415 ", "restaurant_id": "rest-69dccb8159c94eb "}
    )

    assert item.id == "menu-8bad2fa32f89415"
    assert item.restaurant_id == "rest-69dccb8159c94eb"


@pytest.mark.parametrize("restaurant_id", INVALID_RESTAURANT_IDS)
def test_menu_item_rejects_invalid_restaurant_id(menu_item_record, restaurant_id):
    with pytest.raises(ValidationError) as error:
        MenuItem(**{**menu_item_record, "restaurant_id": restaurant_id})

    assert error.value.errors()[0]["type"] == "string_pattern_mismatch"
    assert error.value.errors()[0]["loc"] == ("restaurant_id",)
