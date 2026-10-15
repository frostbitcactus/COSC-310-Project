import uuid

from app.repositories.menu_item_write_repository import MenuItemWriteRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItemReading, MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating


class MenuItemNotFoundError(LookupError):
    pass


class InvalidMenuCategoryError(ValueError):
    pass


class MenuItemIdConflictError(RuntimeError):
    pass


def to_menu_item_reading(item: dict) -> MenuItemReading:
    discounted_price = round(item["original_price"] * (1 - item["discount_fraction"]), 2)
    return MenuItemReading(
        **item,
        discounted_price=discounted_price,
        is_discounted=item["discount_fraction"] > 0,
    )


class MenuItemWriteService:
    def __init__(self, menu_repository: MenuItemWriteRepository,
                 restaurant_repository: RestaurantRepository):
        self.menu_repository = menu_repository
        self.restaurant_repository = restaurant_repository

    def _get_restaurant(self, restaurant_id):
        restaurant = self.restaurant_repository.get_by_id(restaurant_id)
        if restaurant is None:
            raise MenuItemNotFoundError("Restaurant not found")
        return restaurant

    def _check_category(self, category, restaurant):
        if category not in restaurant.menu_categories:
            raise InvalidMenuCategoryError("Menu category must belong to this restaurant")

    def create_menu_item(self, restaurant_id: str, data: MenuItemWriting) -> MenuItemReading:
        restaurant = self._get_restaurant(restaurant_id)
        self._check_category(data.menu_category, restaurant)
        # Keep the agreed prefix and 15-character UUID suffix.
        for _ in range(3):
            item_id = "menu-" + uuid.uuid4().hex[:15]
            try:
                item = self.menu_repository.create_menu_item(data, restaurant_id, item_id)
            except ValueError as error:
                if str(error) != "Menu item ID already exists":
                    raise
                continue
            return to_menu_item_reading(item)
        raise MenuItemIdConflictError("Could not allocate a unique menu item ID. Please try again")

    def update_menu_item(self, restaurant_id: str, item_id: str,
                         data: MenuItemUpdating) -> MenuItemReading:
        restaurant = self._get_restaurant(restaurant_id)
        if "menu_category" in data.model_fields_set:
            self._check_category(data.menu_category, restaurant)
        item = self.menu_repository.update_menu_item(data, item_id, restaurant_id)
        if item is None:
            raise MenuItemNotFoundError("Menu item not found for this restaurant")
        return to_menu_item_reading(item)
