import uuid

from app.repositories.menu_item_repository import DuplicateMenuItemIdError, MenuItemRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItem, MenuItemReading, MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating
from app.services.menu_item_response import to_menu_item_reading


class RestaurantNotFoundError(LookupError):
    pass


class MenuItemNotFoundError(LookupError):
    pass


class MenuItemUnavailableError(Exception):
    pass


class InvalidMenuCategoryError(ValueError):
    pass


class MenuItemIdConflictError(RuntimeError):
    pass


class MenuItemService:
    def __init__(self, menu_item_repository: MenuItemRepository,
                 restaurant_repository: RestaurantRepository):
        self.menu_item_repository = menu_item_repository
        self.restaurant_repository = restaurant_repository

    def get_menu(self, restaurant_id: str) -> list[MenuItemReading]:
        self._get_restaurant(restaurant_id)
        return [_reading(item) for item in self.menu_item_repository.get_all(restaurant_id)]

    def get_menu_item(self, restaurant_id: str, menu_item_id: str) -> MenuItemReading:
        self._get_restaurant(restaurant_id)
        item = self.menu_item_repository.get_by_id(menu_item_id, restaurant_id)
        if item is None:
            raise MenuItemNotFoundError(menu_item_id)
        return _reading(item)

    def get_orderable_menu_item(self, restaurant_id: str, menu_item_id: str) -> MenuItemReading:
        item = self.get_menu_item(restaurant_id, menu_item_id)
        if not item.available:
            raise MenuItemUnavailableError(menu_item_id)
        return item

    def create_menu_item(self, restaurant_id: str, data: MenuItemWriting) -> MenuItemReading:
        restaurant = self._get_restaurant(restaurant_id)
        self._check_category(data.menu_category, restaurant)
        for _ in range(3):
            item_id = "menu-" + uuid.uuid4().hex[:15]
            try:
                item = self.menu_item_repository.create_menu_item(data, restaurant_id, item_id)
            except DuplicateMenuItemIdError:
                continue
            return _reading(item)
        raise MenuItemIdConflictError("Could not allocate a unique menu item ID. Please try again")

    def update_menu_item(self, restaurant_id: str, menu_item_id: str,
                         data: MenuItemUpdating) -> MenuItemReading:
        restaurant = self._get_restaurant(restaurant_id)
        if "menu_category" in data.model_fields_set:
            self._check_category(data.menu_category, restaurant)
        item = self.menu_item_repository.update_menu_item(data, menu_item_id, restaurant_id)
        if item is None:
            raise MenuItemNotFoundError(menu_item_id)
        return _reading(item)

    def _get_restaurant(self, restaurant_id: str):
        restaurant = self.restaurant_repository.get_by_id(restaurant_id)
        if restaurant is None:
            raise RestaurantNotFoundError(restaurant_id)
        return restaurant

    def _check_category(self, category: str, restaurant) -> None:
        if category not in restaurant.menu_categories:
            raise InvalidMenuCategoryError("Menu category must belong to this restaurant")


def _reading(item: MenuItem) -> MenuItemReading:
    return to_menu_item_reading(item.model_dump())
