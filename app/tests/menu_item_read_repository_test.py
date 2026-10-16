import pytest
from pydantic import ValidationError

from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.schemas.menu_item import MenuItem


def test_repository_returns_only_the_requested_restaurants_items(menu_path):
    items = MenuItemReadRepository(menu_path).get_all("rest-69dccb8159c94eb")

    assert [item.id for item in items] == ["menu-8bad2fa32f89415"]
    assert all(isinstance(item, MenuItem) for item in items)


def test_repository_returns_empty_list_when_restaurant_has_no_items(menu_path, empty_menu_restaurant_id):
    assert MenuItemReadRepository(menu_path).get_all(empty_menu_restaurant_id) == []


def test_repository_returns_empty_list_when_menu_file_does_not_exist(tmp_path):
    assert MenuItemReadRepository(tmp_path / "missing.json").get_all("rest-69dccb8159c94eb") == []


def test_repository_reads_saved_data_through_a_new_instance(menu_path, menu_item_records, write_json):
    MenuItemReadRepository(menu_path).get_all("rest-69dccb8159c94eb")

    added = {**menu_item_records[0], "id": "menu-0000000000000a1", "name": "Calzone"}
    write_json(menu_path, menu_item_records + [added])

    items = MenuItemReadRepository(menu_path).get_all("rest-69dccb8159c94eb")

    assert [item.name for item in items] == ["Margherita Pizza", "Calzone"]


def test_repository_fails_loudly_on_invalid_stored_record(menu_path, menu_item_records, write_json):
    write_json(menu_path, [{**menu_item_records[0], "id": "item-1"}])

    with pytest.raises(ValidationError):
        MenuItemReadRepository(menu_path).get_all("rest-69dccb8159c94eb")


def test_repository_finds_item_by_id_and_restaurant(menu_path):
    item = MenuItemReadRepository(menu_path).get_by_id("menu-8bad2fa32f89415", "rest-69dccb8159c94eb")

    assert isinstance(item, MenuItem)
    assert item.name == "Margherita Pizza"


def test_repository_returns_none_for_missing_item(menu_path):
    assert MenuItemReadRepository(menu_path).get_by_id("menu-ffffffffffffff0", "rest-69dccb8159c94eb") is None


def test_repository_returns_none_for_item_from_another_restaurant(menu_path):
    assert MenuItemReadRepository(menu_path).get_by_id("menu-8bad2fa32f89415", "rest-12512ce6e8ed402") is None
