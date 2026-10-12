import json

import pytest


# Example stored menu-item records shared across test files. They follow the shape of
# data/menu_items.json but live here so tests never read or modify the committed data.
MENU_ITEM_RECORDS: list[dict] = [
    {
        "id": "menu-8bad2fa32f89415",
        "restaurant_id": "rest-69dccb8159c94eb",
        "name": "Margherita Pizza",
        "menu_category": "Pizza",
        "original_price": 18.50,
        "description": "Tomato sauce, mozzarella, and basil",
        "discount_fraction": 0.3,
        "picture_path": "images/placeholder.png",
        "available": True,
    },
    {
        "id": "menu-ac06ed8937a24f5",
        "restaurant_id": "rest-12512ce6e8ed402",
        "name": "Spaghetti and Meatballs",
        "menu_category": "Pasta",
        "original_price": 22.00,
        "description": "Spaghetti, beef meatballs, tomato sauce, and parmesan",
        "discount_fraction": 0.1,
        "picture_path": "images/placeholder.png",
        "available": True,
    },
]


@pytest.fixture
def menu_item_records() -> list[dict]:
    return [dict(record) for record in MENU_ITEM_RECORDS]


@pytest.fixture
def menu_item_record(menu_item_records) -> dict:
    return menu_item_records[0]


# Restaurants matching the example menu items, plus one restaurant with no menu items.
EMPTY_MENU_RESTAURANT_ID = "rest-0a1b2c3d4e5f607"


def _restaurant_record(restaurant_id: str, name: str) -> dict:
    return {
        "id": restaurant_id,
        "name": name,
        "cuisine": "Italian",
        "rating": 4.5,
        "review_count": 100,
        "delivery_time_min": 20,
        "delivery_time_max": 30,
        "delivery_fee": 2.99,
        "order_min_allowed_to_deliver": 15,
        "address": "901 Columbus Ave, San Francisco, CA 94133",
        "menu_categories": ["Pizza", "Pasta", "Dessert", "Starters"],
    }


RESTAURANT_RECORDS: list[dict] = [
    _restaurant_record("rest-69dccb8159c94eb", "Mama Rosa's Pizza"),
    _restaurant_record("rest-12512ce6e8ed402", "Rosa's Pasta"),
    _restaurant_record(EMPTY_MENU_RESTAURANT_ID, "Empty Kitchen"),
]


@pytest.fixture
def write_json():
    def write(path, records) -> None:
        with open(path, "w") as file:
            json.dump(records, file)

    return write


@pytest.fixture
def empty_menu_restaurant_id() -> str:
    return EMPTY_MENU_RESTAURANT_ID


@pytest.fixture
def menu_path(tmp_path, menu_item_records, write_json):
    path = tmp_path / "menu_items.json"
    write_json(path, menu_item_records)
    return path


@pytest.fixture
def restaurants_path(tmp_path, write_json):
    path = tmp_path / "restaurants.json"
    write_json(path, [dict(record) for record in RESTAURANT_RECORDS])
    return path
