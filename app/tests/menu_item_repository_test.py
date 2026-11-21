import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.repositories.menu_item_repository import DuplicateMenuItemIdError, MenuItemRepository
from app.schemas.menu_item import MenuItem, MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating


REST_1 = "rest-111111111111111"
REST_2 = "rest-222222222222222"
ITEM_1 = "menu-000000000000001"
ITEM_2 = "menu-000000000000002"
ITEM_3 = "menu-000000000000003"
ITEM_4 = "menu-000000000000004"


def test_repository_returns_only_the_requested_restaurants_items(menu_path):
    items = MenuItemRepository(menu_path).get_all("rest-69dccb8159c94eb")

    assert [item.id for item in items] == ["menu-8bad2fa32f89415"]
    assert all(isinstance(item, MenuItem) for item in items)


def test_repository_returns_empty_list_when_restaurant_has_no_items(menu_path, empty_menu_restaurant_id):
    assert MenuItemRepository(menu_path).get_all(empty_menu_restaurant_id) == []


def test_repository_returns_empty_list_when_menu_file_does_not_exist(tmp_path):
    assert MenuItemRepository(tmp_path / "missing.json").get_all("rest-69dccb8159c94eb") == []


def test_repository_reads_saved_data_through_a_new_instance(menu_path, menu_item_records, write_json):
    MenuItemRepository(menu_path).get_all("rest-69dccb8159c94eb")

    added = {**menu_item_records[0], "id": "menu-0000000000000a1", "name": "Calzone"}
    write_json(menu_path, menu_item_records + [added])

    items = MenuItemRepository(menu_path).get_all("rest-69dccb8159c94eb")

    assert [item.name for item in items] == ["Margherita Pizza", "Calzone"]


def test_repository_fails_loudly_on_invalid_stored_record(menu_path, menu_item_records, write_json):
    write_json(menu_path, [{**menu_item_records[0], "id": "item-1"}])

    with pytest.raises(ValidationError):
        MenuItemRepository(menu_path).get_all("rest-69dccb8159c94eb")


def test_repository_finds_item_by_id_and_restaurant(menu_path):
    item = MenuItemRepository(menu_path).get_by_id("menu-8bad2fa32f89415", "rest-69dccb8159c94eb")

    assert isinstance(item, MenuItem)
    assert item.name == "Margherita Pizza"


def test_repository_returns_none_for_missing_item(menu_path):
    assert MenuItemRepository(menu_path).get_by_id("menu-ffffffffffffff0", "rest-69dccb8159c94eb") is None


def test_repository_returns_none_for_item_from_another_restaurant(menu_path):
    assert MenuItemRepository(menu_path).get_by_id("menu-8bad2fa32f89415", "rest-12512ce6e8ed402") is None


@pytest.fixture
def item_data():
    return MenuItemWriting(name="Pepperoni Pizza", menu_category="Pizza", original_price=12.50,
                           description="Pepperoni and cheese", picture_path="images/pizza.png")


@pytest.fixture
def menu_file(tmp_path, item_data):
    path = tmp_path / "menu_items.json"
    records = [
        {"id": ITEM_1, "restaurant_id": REST_1, **item_data.model_dump(mode="json")},
        {"id": ITEM_2, "restaurant_id": REST_2, **item_data.model_dump(mode="json")},
    ]
    path.write_text(json.dumps(records), encoding="utf-8")
    return path


def read_items(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_create_preserves_existing_records_and_persists(menu_file, item_data):
    before = read_items(menu_file)
    repository = MenuItemRepository(menu_file)
    saved = repository.create_menu_item(item_data, REST_1, ITEM_3)
    stored = saved.model_dump(mode="json")
    assert read_items(menu_file) == before + [stored]
    assert saved.id == ITEM_3
    assert saved.restaurant_id == REST_1
    assert saved.picture_path == Path("images/pizza.png")
    assert "discounted_price" not in stored
    reopened = MenuItemRepository(menu_file)
    assert reopened.get_by_id(ITEM_3, REST_1) == saved
    assert read_items(reopened.path) == before + [stored]


def test_create_initializes_missing_file(tmp_path, item_data):
    path = tmp_path / "menu_items.json"
    saved = MenuItemRepository(path).create_menu_item(item_data, REST_1, ITEM_1)
    assert read_items(path) == [saved.model_dump(mode="json")]


def test_duplicate_id_does_not_change_storage(menu_file, item_data):
    before = menu_file.read_bytes()
    with pytest.raises(DuplicateMenuItemIdError):
        MenuItemRepository(menu_file).create_menu_item(item_data, REST_2, ITEM_1)
    assert menu_file.read_bytes() == before


def test_update_preserves_ids_omitted_fields_and_other_items(menu_file):
    before = read_items(menu_file)
    changes = MenuItemUpdating(name="New Pizza", original_price=4.236, available=False, discount_fraction=0)
    saved = MenuItemRepository(menu_file).update_menu_item(changes, ITEM_1, REST_1)
    expected = {**before[0], "name": "New Pizza", "original_price": 4.24,
                "available": False, "discount_fraction": 0}
    assert saved.model_dump(mode="json") == expected
    assert read_items(menu_file) == [expected, before[1]]
    assert MenuItemRepository(menu_file).get_by_id(ITEM_1, REST_1) == saved


@pytest.mark.parametrize("item_id,restaurant_id", [
    ("missing", REST_1), (ITEM_1, REST_2),
])
def test_missing_or_wrong_parent_does_not_write(menu_file, item_id, restaurant_id):
    before = menu_file.read_bytes()
    result = MenuItemRepository(menu_file).update_menu_item(
        MenuItemUpdating(name="Changed"), item_id, restaurant_id,
    )
    assert result is None
    assert menu_file.read_bytes() == before


def test_empty_update_does_not_rewrite_file(menu_file):
    before = menu_file.read_bytes()
    result = MenuItemRepository(menu_file).update_menu_item(MenuItemUpdating(), ITEM_1, REST_1)
    assert result.model_dump(mode="json") == read_items(menu_file)[0]
    assert menu_file.read_bytes() == before


@pytest.mark.parametrize("contents", ['not json', '{}', '["not an item"]', '[{"id": "x"}]'])
def test_bad_storage_is_not_overwritten(tmp_path, item_data, contents):
    path = tmp_path / "menu_items.json"
    path.write_text(contents)
    with pytest.raises(ValueError):
        MenuItemRepository(path).create_menu_item(item_data, REST_1, ITEM_3)
    assert path.read_text() == contents


def test_failed_replacement_preserves_old_file(menu_file, item_data, monkeypatch):
    before = menu_file.read_bytes()

    def fail_replace(self, target):
        raise OSError("Simulated write failure")

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(OSError, match="Simulated"):
        MenuItemRepository(menu_file).create_menu_item(item_data, REST_1, ITEM_3)
    assert menu_file.read_bytes() == before
    assert list(menu_file.parent.glob("*.tmp")) == []


def test_two_writer_instances_preserve_both_creations(menu_file, item_data):
    def create(item_id):
        return MenuItemRepository(menu_file).create_menu_item(item_data, REST_1, item_id)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(create, [ITEM_3, ITEM_4]))
    assert {item["id"] for item in read_items(menu_file)} == {ITEM_1, ITEM_2, ITEM_3, ITEM_4}


@pytest.mark.parametrize("contents", ['{}', '["not an item"]', '[{"id": "x"}]'])
def test_reads_reject_the_same_bad_storage_as_writes(tmp_path, contents):
    path = tmp_path / "menu_items.json"
    path.write_text(contents)
    with pytest.raises(ValueError):
        MenuItemRepository(path).get_all(REST_1)
    with pytest.raises(ValueError):
        MenuItemRepository(path).get_by_id(ITEM_1, REST_1)


def test_reads_reject_duplicate_stored_ids(menu_file):
    records = read_items(menu_file)
    menu_file.write_text(json.dumps(records + [records[0]]), encoding="utf-8")
    with pytest.raises(ValueError, match="unique"):
        MenuItemRepository(menu_file).get_all(REST_1)


@pytest.mark.parametrize("restaurant_id,item_id", [("restaurant-1", ITEM_3), (REST_1, "item-3")])
def test_create_rejects_ids_that_reads_could_not_load(menu_file, item_data, restaurant_id, item_id):
    before = menu_file.read_bytes()
    with pytest.raises(ValidationError):
        MenuItemRepository(menu_file).create_menu_item(item_data, restaurant_id, item_id)
    assert menu_file.read_bytes() == before


def test_update_rejects_a_result_reads_could_not_load(menu_file):
    before = menu_file.read_bytes()
    with pytest.raises(ValidationError):
        MenuItemRepository(menu_file).update_menu_item(MenuItemUpdating.model_construct(original_price=-1, _fields_set={"original_price"}), ITEM_1, REST_1)
    assert menu_file.read_bytes() == before
