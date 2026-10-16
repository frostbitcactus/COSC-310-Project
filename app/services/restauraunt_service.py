import uuid
from app.schemas.restaurant import RestaurantReading, RestaurantWriting, RestaurantUpdating
from app.schemas.menu_item import MenuItem
from app.repositories.restaurant_repository import RestaurantRepository
from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.core.config import get_menu_items_path

class RestaurantService:
    def __init__(self,repository:RestaurantRepository):
        self.repository = repository

    def get_all_restaurants(
        self,
        name: str | None = None,
        cuisine: str | None = None
    ):
        restaurants = self.repository.get_all()

        if name:
            search_name = name.strip().casefold()

            restaurants = [
                restaurant
                for restaurant in restaurants
                if search_name in restaurant.name.casefold()
            ]

        if cuisine:
            search_cuisine = cuisine.strip().casefold()

            restaurants = [
                restaurant
                for restaurant in restaurants
                if restaurant.cuisine.casefold() == search_cuisine
            ]

        return restaurants

    def get_restaurant_by_id(self,restaurant_id):

        return self.repository.get_by_id(restaurant_id)

    def create_restaurant(self, data : RestaurantWriting) -> RestaurantReading | None :
        restaurant_id = "rest-" + str(uuid.uuid4()).replace("-", "")[:15]

        return self.repository.create_restaurant(restaurant_id, data)

    def update_restaurant(self, restaurant_id : str, data : RestaurantUpdating) -> RestaurantReading | None:

        for required_field in RestaurantWriting.model_fields:
            if(required_field in data.model_fields_set and getattr(data, required_field) is None):
                raise ValueError(f"Restaurant {required_field} cannot be null.")

        if data.menu_categories is not None:
            restaurant : RestaurantReading | None = self.get_restaurant_by_id(restaurant_id)

            if restaurant is not None:
                removed_menu_categories = (set(restaurant.menu_categories) - set(data.menu_categories))
                menu_items : list[MenuItem] = MenuItemReadRepository(get_menu_items_path()).get_all(restaurant_id)

                for menu_item in menu_items:
                    if menu_item.menu_category in removed_menu_categories:
                        raise ValueError(f"Menu Category: {menu_item.menu_category} is still used by menu.")
                            
        return self.repository.update_restaurant(restaurant_id, data)
    
