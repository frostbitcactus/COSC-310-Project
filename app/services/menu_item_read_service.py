from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItem, MenuItemReading


class RestaurantNotFoundError(Exception):
    """Raised when a menu is requested for a restaurant that does not exist."""


class MenuItemReadService:
    def __init__(
        self,
        menu_item_repository: MenuItemReadRepository,
        restaurant_repository: RestaurantRepository,
    ):
        self.menu_item_repository = menu_item_repository
        self.restaurant_repository = restaurant_repository

    def get_menu(self, restaurant_id: str) -> list[MenuItemReading]:
        """Return a restaurant's menu items with calculated prices, including unavailable items."""
        if self.restaurant_repository.get_by_id(restaurant_id) is None:
            raise RestaurantNotFoundError(restaurant_id)

        return [to_reading(item) for item in self.menu_item_repository.get_all(restaurant_id)]


def to_reading(item: MenuItem) -> MenuItemReading:
    """Add the calculated discount fields to a stored menu item."""
    discounted_price = round(item.original_price * (1 - item.discount_fraction), 2)

    return MenuItemReading(
        **item.model_dump(),
        discounted_price=discounted_price,
        is_discounted=item.discount_fraction > 0,
    )
