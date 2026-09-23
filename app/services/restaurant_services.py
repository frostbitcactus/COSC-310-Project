from app.schemas.restaurant_schema import RestaurantCreate, RestaurantRead, RestaurantUpdate
from app.repositories.restaurant_repo import RestaurantRepository

class RestaurantService():
    def __int__(self):
        pass

    def get_restaurant_by_id(self, restaurant_id : int) -> RestaurantRead:
            
        repository : RestaurantRepository = RestaurantRepository("app/data/restaurants.json") # Change Later
        restaurants : list[dict] = repository.get_restaurants()

        for current_restaurant in restaurants:
            if(current_restaurant["restaurant_id"] == restaurant_id):
                return RestaurantRead(**current_restaurant)
        
        return RestaurantRead(**{})

    ## Implement Creation and Update Later