from app.schemas.restaurant import Restaurant
from app.repositories.restaurant_repository import RestaurantRepository

class RestaurantService:
    def __init__(self,repository:RestaurantRepository):
        self.repository = repository

    def get_all_restaurants(self):
         
        return self.repository.get_all()


    def get_restaurant_by_id(self,restaurant_id):

        return self.repository.get_by_id(restaurant_id)
