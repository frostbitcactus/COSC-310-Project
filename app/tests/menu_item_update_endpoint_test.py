import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.repositories.menu_item_write_repository import MenuItemWriteRepository
from app.schemas.menu_item_update import MenuItemUpdating
from app.services.menu_item_write_service import (
    InvalidMenuCategoryError, MenuItemNotFoundError, MenuItemWriteService,
)
from app.tests.menu_write_fixtures import (
    REST_ID, OTHER_REST_ID, ITEM_ID, item_payload, isolated_menu_data, write_service, menu_client,
)


def test_update_service_passes_only_requested_fields(item_payload):
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza", "Sides"])
    menu = Mock(spec=MenuItemWriteRepository)
    menu.update_menu_item.return_value = {**item_payload, "id": ITEM_ID, "restaurant_id": REST_ID,
                                        "original_price": 0, "available": False}
    data = MenuItemUpdating(original_price=0, available=False)
    saved = MenuItemWriteService(menu, restaurants).update_menu_item(REST_ID, ITEM_ID, data)
    menu.update_menu_item.assert_called_once_with(data, ITEM_ID, REST_ID)
    assert saved.id == ITEM_ID
    assert saved.discounted_price == 0
    assert saved.available is False


@pytest.mark.parametrize("exists,category,error", [
    (False, "Pizza", MenuItemNotFoundError), (True, "Dessert", InvalidMenuCategoryError),
])
def test_update_service_rejects_before_writing(exists, category, error):
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza"]) if exists else None
    menu = Mock(spec=MenuItemWriteRepository)
    with pytest.raises(error):
        MenuItemWriteService(menu, restaurants).update_menu_item(REST_ID, ITEM_ID, MenuItemUpdating(menu_category=category))
    menu.update_menu_item.assert_not_called()


def test_update_service_rejects_missing_item():
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza"])
    menu = Mock(spec=MenuItemWriteRepository)
    menu.update_menu_item.return_value = None
    with pytest.raises(MenuItemNotFoundError):
        MenuItemWriteService(menu, restaurants).update_menu_item(REST_ID, ITEM_ID, MenuItemUpdating(name="New name"))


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
    assert MenuItemWriteRepository(menu)._read_items() == [stored]


@pytest.mark.parametrize("restaurant_id,item_id", [
    ("rest-333333333333333", ITEM_ID), (REST_ID, "menu-bbbbbbbbbbbbbbb"), (OTHER_REST_ID, ITEM_ID),
])
def test_update_missing_or_wrong_parent_does_not_write(menu_client, isolated_menu_data, restaurant_id, item_id):
    _, menu = isolated_menu_data
    before = menu.read_bytes()
    response = menu_client.patch(f"/restaurants/{restaurant_id}/menu/{item_id}", json={"name": "Changed"})
    assert response.status_code == 404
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


def test_create_then_update_through_actual_endpoints(menu_client, item_payload):
    created=menu_client.post(f"/restaurants/{REST_ID}/menu",json=item_payload)
    assert created.status_code==201
    item_id=created.json()["id"]
    updated=menu_client.patch(f"/restaurants/{REST_ID}/menu/{item_id}",json={"name":"Cheese Pizza","discount_fraction":0.5})
    assert updated.status_code==200
    assert updated.json()["id"]==item_id
    assert updated.json()["name"]=="Cheese Pizza"
    assert updated.json()["discounted_price"]==6.25


def test_update_route_is_registered_in_docs(menu_client):
    schema=menu_client.get("/openapi.json").json()
    route=schema["paths"]["/restaurants/{restaurant_id}/menu/{item_id}"]["patch"]
    assert route["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].endswith("MenuItemReading")
