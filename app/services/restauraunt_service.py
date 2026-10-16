import uuid
from app.schemas.restaurant import RestaurantReading, RestaurantWriting, RestaurantUpdating
from app.repositories.restaurant_repository import RestaurantRepository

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

        if "name" in data.model_fields_set and data.name is None:
            raise ValueError("Restaurant name cannot be null.")
        
        return self.repository.update_restaurant(restaurant_id, data)
    
