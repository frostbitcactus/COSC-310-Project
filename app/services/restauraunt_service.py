import uuid
from app.schemas.restaurant import RestaurantReading, RestaurantWriting, RestaurantUpdating
from app.repositories.restaurant_repository import RestaurantRepository

class RestaurantService:
    def __init__(self,repository:RestaurantRepository):
        self.repository = repository

    def get_all_restaurants(self):
         
        return self.repository.get_all()


    def get_restaurant_by_id(self,restaurant_id):

        return self.repository.get_by_id(restaurant_id)

    def create_restaurant(self, data : RestaurantWriting) -> RestaurantReading | None :
        restaurant_id = "rest-" + str(uuid.uuid4()).replace("-", "")[:15]

        return self.repository.create_restaurant(restaurant_id, data)

    def update_restaurant(self, restaurant_id : str, data : RestaurantUpdating) -> RestaurantReading | None:
        
        return self.repository.update_restaurant(restaurant_id, data)
    
