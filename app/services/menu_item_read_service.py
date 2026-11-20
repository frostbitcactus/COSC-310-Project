from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItemReading
from app.services.menu_item_response import to_menu_item_reading


class RestaurantNotFoundError(Exception):
    pass


class MenuItemNotFoundError(Exception):
    pass

class MenuItemUnavailableError(Exception):
    pass

class MenuItemReadService:
    def __init__(
        self,
        menu_item_repository: MenuItemReadRepository,
        restaurant_repository: RestaurantRepository,
    ):
        self.menu_item_repository = menu_item_repository
        self.restaurant_repository = restaurant_repository

    def get_menu(self, restaurant_id: str) -> list[MenuItemReading]:
        if self.restaurant_repository.get_by_id(restaurant_id) is None:
            raise RestaurantNotFoundError(restaurant_id)

        return [
            to_menu_item_reading(item.model_dump())
            for item in self.menu_item_repository.get_all(restaurant_id)
        ]

    def get_menu_item(self, restaurant_id: str, menu_item_id: str) -> MenuItemReading:
        if self.restaurant_repository.get_by_id(restaurant_id) is None:
            raise RestaurantNotFoundError(restaurant_id)

        item = self.menu_item_repository.get_by_id(menu_item_id, restaurant_id)

        if item is None:
            raise MenuItemNotFoundError(menu_item_id)

        return to_menu_item_reading(item.model_dump())

    def get_orderable_menu_item(self, restaurant_id : str, menu_item_id : str) -> MenuItemReading:

        item = self.get_menu_item(restaurant_id, menu_item_id)

        if not item.available:
            raise MenuItemUnavailableError(menu_item_id)

        return item
