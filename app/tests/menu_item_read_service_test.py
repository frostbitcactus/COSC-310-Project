import pytest

from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.services.menu_item_read_service import (
    MenuItemNotFoundError,
    MenuItemReadService,
    RestaurantNotFoundError,
    MenuItemUnavailableError
)


@pytest.fixture
def service(menu_path, restaurants_path):
    return MenuItemReadService(MenuItemReadRepository(menu_path), RestaurantRepository(restaurants_path))


def test_service_returns_empty_list_for_existing_restaurant_without_items(service, empty_menu_restaurant_id):
    assert service.get_menu(empty_menu_restaurant_id) == []


def test_service_raises_for_unknown_restaurant(service):
    with pytest.raises(RestaurantNotFoundError):
        service.get_menu("rest-ffffffffffffff0")


def test_service_calculates_discounted_price(service):
    item = service.get_menu("rest-69dccb8159c94eb")[0]

    assert item.original_price == 18.50
    assert item.discounted_price == 12.95
    assert item.is_discounted is True


def test_service_leaves_undiscounted_price_unchanged(service, menu_path, menu_item_records, write_json):
    write_json(menu_path, [{**menu_item_records[0], "discount_fraction": 0}])

    item = service.get_menu("rest-69dccb8159c94eb")[0]

    assert item.discounted_price == 18.50
    assert item.is_discounted is False


def test_service_rounds_discounted_price_to_two_decimal_places(service, menu_path, menu_item_records, write_json):
    write_json(menu_path, [{**menu_item_records[0], "original_price": 9.99, "discount_fraction": 0.15}])

    item = service.get_menu("rest-69dccb8159c94eb")[0]

    assert item.discounted_price == 8.49


def test_service_keeps_unavailable_items(service, menu_path, menu_item_records, write_json):
    write_json(menu_path, [{**menu_item_records[0], "available": False}])

    menu = service.get_menu("rest-69dccb8159c94eb")

    assert len(menu) == 1
    assert menu[0].available is False


def test_service_returns_one_item_with_calculated_price(service):
    item = service.get_menu_item("rest-69dccb8159c94eb", "menu-8bad2fa32f89415")

    assert item.id == "menu-8bad2fa32f89415"
    assert item.restaurant_id == "rest-69dccb8159c94eb"
    assert item.discounted_price == 12.95
    assert item.is_discounted is True


def test_service_item_lookup_raises_for_unknown_restaurant(service):
    with pytest.raises(RestaurantNotFoundError):
        service.get_menu_item("rest-ffffffffffffff0", "menu-8bad2fa32f89415")


def test_service_item_lookup_raises_for_missing_item(service):
    with pytest.raises(MenuItemNotFoundError):
        service.get_menu_item("rest-69dccb8159c94eb", "menu-ffffffffffffff0")


def test_service_item_lookup_raises_for_item_from_another_restaurant(service):
    with pytest.raises(MenuItemNotFoundError):
        service.get_menu_item("rest-12512ce6e8ed402", "menu-8bad2fa32f89415")

def test_service_get_orderable_menu_item_available_item(service):
    item = service.get_orderable_menu_item("rest-69dccb8159c94eb", "menu-8bad2fa32f89415")

    assert item.id == "menu-8bad2fa32f89415"
    assert item.restaurant_id == "rest-69dccb8159c94eb"
    assert item.discounted_price == 12.95
    assert item.is_discounted is True
    assert item.available is True

def test_service_get_orderable_menu_item_rejects_unavailable_item(service, menu_path, menu_item_records, write_json):

    write_json(menu_path,
        [
            {
                **menu_item_records[0],
                "available": False,
            }   
        ]
    ) 

    with pytest.raises(MenuItemUnavailableError):
        service.get_orderable_menu_item("rest-69dccb8159c94eb", "menu-8bad2fa32f89415")

def test_service_get_orderable_menu_item_unknown_restaurant(service):
    with pytest.raises(RestaurantNotFoundError):
        service.get_orderable_menu_item("rest-ffffffffffffff0", "menu-8bad2fa32f89415")

def test_service_get_orderable_menu_item_missing_item(service):
    with pytest.raises(MenuItemNotFoundError):
        service.get_orderable_menu_item("rest-69dccb8159c94eb", "menu-ffffffffffffff0")

def test_service_get_orderable_menu_item_from_another_restaurant(service):
    with pytest.raises(MenuItemNotFoundError):
        service.get_orderable_menu_item("rest-12512ce6e8ed402", "menu-8bad2fa32f89415")
