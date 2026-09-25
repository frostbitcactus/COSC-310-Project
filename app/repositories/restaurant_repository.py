import json
from app.schemas.restaurant import Restaurant

class RestaurantRepository:
    def __init__(self,path):
        self.path = path

    #Get all method
    def get_all(self):
        with open(self.path) as f:
            rest_data = json.load(f)
        return [Restaurant(**item)for item in rest_data]

    #look up by id
    def get_by_id(self,restaurant_id):
        with open(self.path) as f:
            restaurant_data = json.load(f)
            for item in restaurant_data:
                if item["id"] == restaurant_id:
                    return Restaurant(**item)


    