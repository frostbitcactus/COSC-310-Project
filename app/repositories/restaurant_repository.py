import json, os
from app.schemas.restaurant import Restaurant,RestaurantReading, RestaurantUpdating, RestaurantWriting

class RestaurantRepository:
    def __init__(self,path):
        self.path = path

    """
        Deprecated: This function may be removed. It is only kept due to remaining dependencies
        Replace it with get_all_restaurant()
    """
    #Get all method
    def get_all(self):
        with open(self.path) as f:
            rest_data = json.load(f)
        return [Restaurant(**item)for item in rest_data]

    """
        Deprecated: This function may be removed. It is only kept due to remaining dependencies
        Replace it with get_restaurant_by_id()
    """    
    #look up by id
    def get_by_id(self,restaurant_id):
        with open(self.path) as f:
            restaurant_data = json.load(f)
            for item in restaurant_data:
                if item["id"] == restaurant_id:
                    return Restaurant(**item)

    def get_all_restaurants(self):
        with open(self.path, "r") as f:
            rest_data = json.load(f)

        return [RestaurantReading(**item)for item in rest_data]

    def get_restaurant_by_id(self, restaurant_id : str) -> RestaurantReading | None:
        with open(self.path, "r") as f:
            restaurant_data = json.load(f)
            for item in restaurant_data:
                if item["id"] == restaurant_id:
                    return RestaurantReading(**item)


    def create_restaurant(self, restaurant_id : str, data : RestaurantWriting) -> RestaurantReading:
        restaurants : list[dict] = []

        if os.path.exists(self.path):
            with open(self.path, "r") as file:
                restaurants = json.load(file)

        new_restaurant = {
        "id" : restaurant_id,
        **data.model_dump()
        }

        restaurants.append(new_restaurant)

        with open(self.path, "w") as file:
            json.dump(restaurants, file, indent = 4)

        return RestaurantReading(**new_restaurant)

    def update_restaurant(self, restaurant_id : str, data : RestaurantUpdating) -> RestaurantReading | None:
        restaurants : list[dict] = []
        
        with open(self.path, "r") as file:
            restaurants = json.load(file)

        for index, restaurant in enumerate(restaurants):
            if(restaurant["id"] == restaurant_id):
                updated_data : dict = data.model_dump()

                for dictionary_keys, values in updated_data.items():
                    restaurant[dictionary_keys] = values

                restaurants[index] = restaurant

                with open(self.path, "w") as file:
                    json.dump(restaurants, file, indent = 4)
                
                return RestaurantReading(**restaurants[index])

        return None


    