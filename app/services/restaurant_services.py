from app.schemas.restaurant_schema import RestaurantCreate, RestaurantRead, RestaurantUpdate
from app.repositories.restaurant_repo import RestaurantRepository

class RestaurantService():
    def __init__(self):
        self.file = "app/data/restaurants.json"

    def _get_restaurants(self) -> list[dict]:

        repository : RestaurantRepository = RestaurantRepository(self.file) 
        restaurants : list[dict] = repository.get_restaurants()

        return restaurants
    
    def get_restaurant_by_id(self, restaurant_id : int) -> RestaurantRead | None:
        for current_restaurant in self._get_restaurants():
            if(current_restaurant["restaurant_id"] == restaurant_id):
                return RestaurantRead(**current_restaurant)
        
        return None     

    def get_restaurants(self) -> list[RestaurantRead]:
        restaurants : list[RestaurantRead] = []

        for current_restaurant in self._get_restaurants():
            restaurants.append(RestaurantRead(**current_restaurant))

        return restaurants

    ## Implement Creation and Update Later