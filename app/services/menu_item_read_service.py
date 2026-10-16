from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItem, MenuItemReading


class RestaurantNotFoundError(Exception):
    pass


class MenuItemNotFoundError(Exception):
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

        return [to_reading(item) for item in self.menu_item_repository.get_all(restaurant_id)]

    def get_menu_item(self, restaurant_id: str, menu_item_id: str) -> MenuItemReading:
        if self.restaurant_repository.get_by_id(restaurant_id) is None:
            raise RestaurantNotFoundError(restaurant_id)

        item = self.menu_item_repository.get_by_id(menu_item_id, restaurant_id)

        if item is None:
            raise MenuItemNotFoundError(menu_item_id)

        return to_reading(item)


def to_reading(item: MenuItem) -> MenuItemReading:
    discounted_price = round(item.original_price * (1 - item.discount_fraction), 2)

    return MenuItemReading(
        **item.model_dump(),
        discounted_price=discounted_price,
        is_discounted=item.discount_fraction > 0,
    )
