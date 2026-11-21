import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.menu_item_write_repository import MenuItemWriteRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.services.menu_item_write_service import MenuItemWriteService

REST_ID = "rest-111111111111111"
OTHER_REST_ID = "rest-222222222222222"
ITEM_ID = "menu-aaaaaaaaaaaaaaa"

def _assign_manager_to_restaurant(restaurant_managers_path, restaurant_id: str):
    with open(restaurant_managers_path, "r") as file:
        managers = json.load(file)

    managers[0]["restaurant_id"] = restaurant_id

    with open(restaurant_managers_path, "w") as file:
        json.dump(managers, file, indent=4)


@pytest.fixture
def item_payload():
    return {"name": "Pepperoni Pizza", "menu_category": "Pizza", "original_price": 12.50,
            "description": "Pepperoni and cheese", "discount_fraction": 0.2,
            "picture_path": "images/pizza.png", "available": True}


@pytest.fixture
def isolated_menu_data(tmp_path, monkeypatch, item_payload, restaurant_managers_path):
    restaurants = tmp_path / "restaurants.json"
    menu = tmp_path / "menu_items.json"
    base = {"name": "Pizza Place", "cuisine": "Italian", "rating": 4.5, "review_count": 10,
            "delivery_time_min": 20, "delivery_time_max": 30, "delivery_fee": 2,
            "order_min_allowed_to_deliver": 10, "address": "Kelowna, BC", "menu_categories": ["Pizza", "Sides"]}
    restaurants.write_text(json.dumps([{**base, "id": REST_ID}, {**base, "id": OTHER_REST_ID}]))
    menu.write_text(json.dumps([{**item_payload, "id": ITEM_ID, "restaurant_id": REST_ID}]))
    monkeypatch.setenv("RESTAURANTS_DATA_PATH", str(restaurants))
    monkeypatch.setenv("MENU_ITEMS_DATA_PATH", str(menu))
    monkeypatch.setenv("RESTAURANT_MANAGERS_DATA_PATH",str(restaurant_managers_path))

    _assign_manager_to_restaurant(restaurant_managers_path, REST_ID)
    
    return restaurants, menu


@pytest.fixture
def write_service(isolated_menu_data):
    restaurants, menu = isolated_menu_data
    return MenuItemWriteService(MenuItemWriteRepository(menu), RestaurantRepository(restaurants))


@pytest.fixture
def menu_client(isolated_menu_data):
    with TestClient(app) as client:
        client.headers.update({"Current-User-Email": "noah.lindqvist.yeg@gmail.com"})
        yield client
