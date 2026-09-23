import json, datetime
from app.schemas.restaurant_schema import RestaurantCreate, RestaurantRead, RestaurantUpdate 

class RestaurantRepository():

    def __init__(self, filepath : str):
        self.filepath = filepath

    def _create_restaurant_id(self, restaurants : list[dict]) -> int:
        restaurant_id = 0

        for current_restaurant in restaurants:
            if current_restaurant["restaurant_id"] > restaurant_id:
                restaurant_id = current_restaurant["restaurant_id"]

        return restaurant_id + 1

    def create_restaurant(self, data : RestaurantCreate) -> RestaurantRead:
        restaurants : list[dict] = []

        with open(self.filepath, "r") as file:
            restaurants = json.load(file)

        date = datetime.datetime.now(datetime.timezone.utc).isoformat()
        new_restaurant = {
            "restaurant_id" : self._create_restaurant_id(restaurants), 
            **data.model_dump(),
            "created_at" : date,
            "updated_at" : date
        }

        restaurants.append(new_restaurant)

        with open(self.filepath, "w") as file:
            json.dump(restaurants, file, indent = 4)
        
        return RestaurantRead(**new_restaurant)
            

    def get_restaurants(self) -> list[dict]:
        restaurants : list[dict] = []
        
        with open(self.filepath, "r") as file:
            restaurants = json.load(file)

        return restaurants

  


    def update_restaurant(self,id : int, data : RestaurantUpdate):
        pass

    def delete_restaurant(self, id : int):
        pass
