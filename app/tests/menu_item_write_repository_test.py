import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from app.repositories.menu_item_write_repository import MenuItemWriteRepository
from app.schemas.menu_item import MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating


@pytest.fixture
def item_data():
    return MenuItemWriting(name="Pepperoni Pizza", menu_category="Pizza", original_price=12.50,
                           description="Pepperoni and cheese", picture_path="images/pizza.png")


@pytest.fixture
def menu_file(tmp_path, item_data):
    path = tmp_path / "menu_items.json"
    records = [
        {"id": "item-1", "restaurant_id": "restaurant-1", **item_data.model_dump(mode="json")},
        {"id": "item-2", "restaurant_id": "restaurant-2", **item_data.model_dump(mode="json")},
    ]
    path.write_text(json.dumps(records), encoding="utf-8")
    return path


def read_items(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_create_preserves_existing_records_and_persists(menu_file, item_data):
    before = read_items(menu_file)
    repository = MenuItemWriteRepository(menu_file)
    saved = repository.create_menu_item(item_data, "restaurant-1", "item-3")
    assert read_items(menu_file) == before + [saved]
    assert saved["id"] == "item-3"
    assert saved["restaurant_id"] == "restaurant-1"
    assert Path(saved["picture_path"]) == Path("images/pizza.png")
    assert "discounted_price" not in saved
    reopened = MenuItemWriteRepository(menu_file)
    assert reopened.update_menu_item(MenuItemUpdating(), "item-3", "restaurant-1") == saved
    assert read_items(reopened.path) == before + [saved]


def test_create_initializes_missing_file(tmp_path, item_data):
    path = tmp_path / "menu_items.json"
    saved = MenuItemWriteRepository(path).create_menu_item(item_data, "restaurant-1", "item-1")
    assert read_items(path) == [saved]


def test_duplicate_id_does_not_change_storage(menu_file, item_data):
    before = menu_file.read_bytes()
    with pytest.raises(ValueError, match="already exists"):
        MenuItemWriteRepository(menu_file).create_menu_item(item_data, "restaurant-2", "item-1")
    assert menu_file.read_bytes() == before


def test_update_preserves_ids_omitted_fields_and_other_items(menu_file):
    before = read_items(menu_file)
    changes = MenuItemUpdating(name="New Pizza", original_price=4.236, available=False, discount_fraction=0)
    saved = MenuItemWriteRepository(menu_file).update_menu_item(changes, "item-1", "restaurant-1")
    expected = {**before[0], "name": "New Pizza", "original_price": 4.24,
                "available": False, "discount_fraction": 0}
    assert saved == expected
    assert read_items(menu_file) == [expected, before[1]]
    reopened = MenuItemWriteRepository(menu_file)
    assert reopened.update_menu_item(MenuItemUpdating(), "item-1", "restaurant-1") == expected


@pytest.mark.parametrize("item_id,restaurant_id", [
    ("missing", "restaurant-1"), ("item-1", "restaurant-2"),
])
def test_missing_or_wrong_parent_does_not_write(menu_file, item_id, restaurant_id):
    before = menu_file.read_bytes()
    result = MenuItemWriteRepository(menu_file).update_menu_item(
        MenuItemUpdating(name="Changed"), item_id, restaurant_id,
    )
    assert result is None
    assert menu_file.read_bytes() == before


def test_empty_update_does_not_rewrite_file(menu_file):
    before = menu_file.read_bytes()
    result = MenuItemWriteRepository(menu_file).update_menu_item(MenuItemUpdating(), "item-1", "restaurant-1")
    assert result == read_items(menu_file)[0]
    assert menu_file.read_bytes() == before


@pytest.mark.parametrize("contents", ['not json', '{}', '["not an item"]', '[{"id": "x"}]'])
def test_bad_storage_is_not_overwritten(tmp_path, item_data, contents):
    path = tmp_path / "menu_items.json"
    path.write_text(contents)
    with pytest.raises(ValueError):
        MenuItemWriteRepository(path).create_menu_item(item_data, "restaurant-1", "item-3")
    assert path.read_text() == contents


def test_failed_replacement_preserves_old_file(menu_file, item_data, monkeypatch):
    before = menu_file.read_bytes()

    def fail_replace(self, target):
        raise OSError("Simulated write failure")

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(OSError, match="Simulated"):
        MenuItemWriteRepository(menu_file).create_menu_item(item_data, "restaurant-1", "item-3")
    assert menu_file.read_bytes() == before
    assert list(menu_file.parent.glob("*.tmp")) == []


def test_two_writer_instances_preserve_both_creations(menu_file, item_data):
    def create(item_id):
        return MenuItemWriteRepository(menu_file).create_menu_item(item_data, "restaurant-1", item_id)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(create, ["item-3", "item-4"]))
    assert {item["id"] for item in read_items(menu_file)} == {"item-1", "item-2", "item-3", "item-4"}
