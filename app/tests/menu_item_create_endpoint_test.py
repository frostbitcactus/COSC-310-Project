import json
import re
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.core.config import PROJECT_ROOT, get_menu_items_path
from app.repositories.menu_item_repository import DuplicateMenuItemIdError, MenuItemRepository
from app.schemas.menu_item import MenuItem, MenuItemWriting
from app.services.menu_item_service import (
    InvalidMenuCategoryError, MenuItemIdConflictError, MenuItemNotFoundError, MenuItemService, RestaurantNotFoundError,
)
from app.tests.menu_write_fixtures import (
    REST_ID, OTHER_REST_ID, ITEM_ID, item_payload, isolated_menu_data, write_service, menu_client,
)


def test_create_service_passes_validated_fields_and_generates_id(item_payload):
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza"])
    menu = Mock(spec=MenuItemRepository)
    menu.create_menu_item.side_effect = lambda data, restaurant_id, item_id: MenuItem(
        **data.model_dump(), id=item_id, restaurant_id=restaurant_id,
    )
    saved = MenuItemService(menu, restaurants).create_menu_item(REST_ID, MenuItemWriting(**item_payload))
    assert re.fullmatch(r"menu-[0-9a-f]{15}", saved.id)
    assert saved.restaurant_id == REST_ID
    assert saved.discounted_price == 10
    assert saved.is_discounted is True
    menu.create_menu_item.assert_called_once()


@pytest.mark.parametrize("exists,category,error", [
    (False, "Pizza", RestaurantNotFoundError), (True, "Dessert", InvalidMenuCategoryError),
])
def test_create_service_rejects_before_writing(item_payload, exists, category, error):
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza"]) if exists else None
    menu = Mock(spec=MenuItemRepository)
    with pytest.raises(error):
        MenuItemService(menu, restaurants).create_menu_item(
            REST_ID, MenuItemWriting(**{**item_payload, "menu_category": category}))
    menu.create_menu_item.assert_not_called()


def test_create_service_retries_id_collision(item_payload):
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza"])
    menu = Mock(spec=MenuItemRepository)
    def create(data, restaurant_id, item_id):
        if menu.create_menu_item.call_count == 1:
            raise DuplicateMenuItemIdError("Menu item ID already exists")
        return MenuItem(**data.model_dump(), id=item_id, restaurant_id=restaurant_id)
    menu.create_menu_item.side_effect = create
    saved = MenuItemService(menu, restaurants).create_menu_item(REST_ID, MenuItemWriting(**item_payload))
    assert saved.id
    assert menu.create_menu_item.call_count == 2


def test_create_service_limits_collision_retries(item_payload):
    restaurants = Mock()
    restaurants.get_by_id.return_value = SimpleNamespace(menu_categories=["Pizza"])
    menu = Mock(spec=MenuItemRepository)
    menu.create_menu_item.side_effect = DuplicateMenuItemIdError("Menu item ID already exists")
    with pytest.raises(MenuItemIdConflictError):
        MenuItemService(menu, restaurants).create_menu_item(REST_ID, MenuItemWriting(**item_payload))
    assert menu.create_menu_item.call_count == 3


def test_create_endpoint_persists_and_returns_calculated_values(menu_client, isolated_menu_data, item_payload):
    _, menu = isolated_menu_data
    before = json.loads(menu.read_text())
    response = menu_client.post(f"/restaurants/{REST_ID}/menu", json={**item_payload, "original_price": 4.236})
    assert response.status_code == 201
    saved = response.json()
    assert re.fullmatch(r"menu-[0-9a-f]{15}", saved["id"])
    assert saved["restaurant_id"] == REST_ID
    assert saved["original_price"] == 4.24
    assert saved["discounted_price"] == 3.39
    assert saved["is_discounted"] is True
    stored = json.loads(menu.read_text())
    assert stored[:-1] == before
    assert stored[-1]["id"] == saved["id"]
    assert "discounted_price" not in stored[-1]
    assert "is_discounted" not in stored[-1]
    assert [item.model_dump(mode="json") for item in MenuItemRepository(menu).get_all(REST_ID)] == stored


@pytest.mark.parametrize("field,value", [
    ("name", " "), ("original_price", -1), ("discount_fraction", 1.1),
    ("id", ITEM_ID), ("restaurant_id", OTHER_REST_ID), ("menu_category", "Dessert"),
])
def test_create_endpoint_invalid_input_leaves_storage_unchanged(menu_client, isolated_menu_data, item_payload, field, value):
    _, menu = isolated_menu_data
    before = menu.read_bytes()
    response = menu_client.post(f"/restaurants/{REST_ID}/menu", json={**item_payload, field: value})
    assert response.status_code == 422
    assert menu.read_bytes() == before


def test_create_endpoint_unknown_restaurant_does_not_write(menu_client, isolated_menu_data, item_payload):
    _, menu = isolated_menu_data
    before = menu.read_bytes()
    response = menu_client.post("/restaurants/rest-333333333333333/menu", json=item_payload)
    assert response.status_code == 404
    assert menu.read_bytes() == before


@pytest.mark.parametrize("fraction,price,discounted", [(0, 8, False), (1, 0, True)])
def test_create_discount_boundaries(menu_client, item_payload, fraction, price, discounted):
    response = menu_client.post(f"/restaurants/{REST_ID}/menu", json={**item_payload, "original_price": 8, "discount_fraction": fraction})
    assert response.status_code == 201
    assert response.json()["discounted_price"] == price
    assert response.json()["is_discounted"] is discounted


def test_menu_data_path_default_and_override(tmp_path, monkeypatch):
    monkeypatch.delenv("MENU_ITEMS_DATA_PATH", raising=False)
    assert get_menu_items_path() == PROJECT_ROOT / "data" / "menu_items.json"
    custom = tmp_path / "custom-menu.json"
    monkeypatch.setenv("MENU_ITEMS_DATA_PATH", str(custom))
    assert get_menu_items_path() == custom.resolve()


def test_create_route_is_registered_in_docs(menu_client):
    assert menu_client.get("/docs").status_code == 200
    schema = menu_client.get("/openapi.json").json()
    route = schema["paths"]["/restaurants/{restaurant_id}/menu"]["post"]
    assert "201" in route["responses"]
    assert route["responses"]["201"]["content"]["application/json"]["schema"]["$ref"].endswith("MenuItemReading")
