import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.repositories.menu_item_repository import DuplicateMenuItemIdError, MenuItemRepository
from app.schemas.menu_item import MenuItem
from app.schemas.menu_item_update import MenuItemUpdating
from app.services.menu_item_service import (
    InvalidMenuCategoryError, MenuItemNotFoundError, MenuItemService, RestaurantNotFoundError,
)
from app.tests.menu_write_fixtures import (
    REST_ID, OTHER_REST_ID, ITEM_ID, item_payload, isolated_menu_data, write_service, menu_client,
)


def test_update_service_passes_only_requested_fields(item_payload):
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza", "Sides"])
    menu = Mock(spec=MenuItemRepository)
    menu.update_menu_item.return_value = MenuItem(**{**item_payload, "id": ITEM_ID, "restaurant_id": REST_ID,
                                                      "original_price": 0, "available": False})
    data = MenuItemUpdating(original_price=0, available=False)
    saved = MenuItemService(menu, restaurants).update_menu_item(REST_ID, ITEM_ID, data)
    menu.update_menu_item.assert_called_once_with(data, ITEM_ID, REST_ID)
    assert saved.id == ITEM_ID
    assert saved.discounted_price == 0
    assert saved.available is False


@pytest.mark.parametrize("exists,category,error", [
    (False, "Pizza", RestaurantNotFoundError), (True, "Dessert", InvalidMenuCategoryError),
])
def test_update_service_rejects_before_writing(exists, category, error):
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza"]) if exists else None
    menu = Mock(spec=MenuItemRepository)
    with pytest.raises(error):
        MenuItemService(menu, restaurants).update_menu_item(REST_ID, ITEM_ID, MenuItemUpdating(menu_category=category))
    menu.update_menu_item.assert_not_called()


def test_update_service_rejects_missing_item():
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza"])
    menu = Mock(spec=MenuItemRepository)
    menu.update_menu_item.return_value = None
    with pytest.raises(MenuItemNotFoundError):
        MenuItemService(menu, restaurants).update_menu_item(REST_ID, ITEM_ID, MenuItemUpdating(name="New name"))


def test_update_endpoint_persists_partial_changes(menu_client, isolated_menu_data):
    _, menu = isolated_menu_data
    before = json.loads(menu.read_text())[0]
    changes = {"name": "New Pizza", "original_price": 4.236, "available": False, "discount_fraction": 0}
    response = menu_client.patch(f"/restaurants/{REST_ID}/menu/{ITEM_ID}", json=changes)
    assert response.status_code == 200
    saved = response.json()
    assert saved["id"] == ITEM_ID
    assert saved["restaurant_id"] == REST_ID
    assert saved["original_price"] == 4.24
    assert saved["available"] is False
    assert saved["discounted_price"] == 4.24
    assert saved["is_discounted"] is False
    stored = json.loads(menu.read_text())[0]
    assert stored == {**before, **changes, "original_price": 4.24}
    assert MenuItemRepository(menu).get_by_id(ITEM_ID, REST_ID).model_dump(mode="json") == stored


@pytest.mark.parametrize("restaurant_id,item_id,status", [
    ("rest-333333333333333", ITEM_ID, 404), (REST_ID, "menu-bbbbbbbbbbbbbbb", 404), (OTHER_REST_ID, ITEM_ID, 403),
])
def test_update_missing_or_wrong_parent_does_not_write(menu_client, isolated_menu_data, restaurant_id, item_id, status):
    _, menu = isolated_menu_data
    before = menu.read_bytes()
    response = menu_client.patch(f"/restaurants/{restaurant_id}/menu/{item_id}", json={"name": "Changed"})
    assert response.status_code == status
    assert menu.read_bytes() == before


@pytest.mark.parametrize("changes", [
    {"name": None}, {"name": " "}, {"original_price": -1}, {"original_price": None},
    {"discount_fraction": 1.1}, {"id": "menu-bbbbbbbbbbbbbbb"},
    {"restaurant_id": OTHER_REST_ID}, {"menu_category": "Dessert"},
])
def test_invalid_update_does_not_write(menu_client, isolated_menu_data, changes):
    _, menu = isolated_menu_data
    before = menu.read_bytes()
    response = menu_client.patch(f"/restaurants/{REST_ID}/menu/{ITEM_ID}", json=changes)
    assert response.status_code == 422
    assert menu.read_bytes() == before


def test_empty_update_keeps_file_unchanged(menu_client, isolated_menu_data):
    _, menu = isolated_menu_data
    before = menu.read_bytes()
    response = menu_client.patch(f"/restaurants/{REST_ID}/menu/{ITEM_ID}", json={})
    assert response.status_code == 200
    assert response.json()["id"] == ITEM_ID
    assert menu.read_bytes() == before


def test_update_category_can_change_to_another_valid_category(menu_client):
    response = menu_client.patch(f"/restaurants/{REST_ID}/menu/{ITEM_ID}", json={"menu_category": "Sides"})
    assert response.status_code == 200
    assert response.json()["menu_category"] == "Sides"


def test_update_preserves_other_restaurants_items(menu_client, isolated_menu_data, item_payload):
    _, menu = isolated_menu_data
    records=json.loads(menu.read_text())
    other={**item_payload, "id": "menu-ccccccccccccccc", "restaurant_id": OTHER_REST_ID}
    menu.write_text(json.dumps(records+[other]))
    response=menu_client.patch(f"/restaurants/{REST_ID}/menu/{ITEM_ID}", json={"description": ""})
    assert response.status_code==200
    assert json.loads(menu.read_text())[1]==other


def test_create_update_and_read_return_consistent_prices(menu_client, item_payload):
    menu_path = f"/restaurants/{REST_ID}/menu"
    created = menu_client.post(menu_path, json=item_payload)
    assert created.status_code == 201
    item_path = f"{menu_path}/{created.json()['id']}"

    first_read = menu_client.get(item_path)
    assert first_read.status_code == 200
    assert first_read.json() == created.json()
    assert first_read.json()["discounted_price"] == 10.0

    updated = menu_client.patch(item_path, json={"name": "Cheese Pizza", "discount_fraction": 0.5})
    assert updated.status_code == 200
    assert updated.json()["id"] == created.json()["id"]
    assert updated.json()["name"] == "Cheese Pizza"
    assert updated.json()["discounted_price"] == 6.25

    second_read = menu_client.get(item_path)
    assert second_read.status_code == 200
    assert second_read.json() == updated.json()

    menu = menu_client.get(menu_path)
    assert menu.status_code == 200
    assert updated.json() in menu.json()


def test_update_route_is_registered_in_docs(menu_client):
    schema=menu_client.get("/openapi.json").json()
    route=schema["paths"]["/restaurants/{restaurant_id}/menu/{item_id}"]["patch"]
    assert route["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].endswith("MenuItemReading")


@pytest.mark.parametrize("picture_path", ["images/new-pizza.png", r"images\new-pizza.png"])
def test_picture_path_update_stays_portable_after_reading_storage(menu_client, isolated_menu_data, picture_path):
    _, menu = isolated_menu_data
    endpoint = f"/restaurants/{REST_ID}/menu/{ITEM_ID}"
    response = menu_client.patch(endpoint, json={"picture_path": picture_path})
    assert response.status_code == 200
    assert response.json()["picture_path"] == "images/new-pizza.png"
    assert json.loads(menu.read_text())[0]["picture_path"] == "images/new-pizza.png"
    loaded = MenuItemRepository(menu).get_by_id(ITEM_ID, REST_ID)
    assert loaded.model_dump(mode="json")["picture_path"] == "images/new-pizza.png"
    assert menu_client.get(endpoint).json()["picture_path"] == "images/new-pizza.png"
