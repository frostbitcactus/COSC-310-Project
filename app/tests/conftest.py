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
