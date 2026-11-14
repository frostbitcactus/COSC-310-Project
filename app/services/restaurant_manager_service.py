
from app.schemas.restaurant_manager import RestaurantManagerReading
from app.repositories.restaurant_manager_repository import RestaurantManagerRepository

class RestaurantManagerNotFound(Exception):
    pass

class RestaurantAlreadyAssigned(Exception):
    pass

class RestaurantManagerService:
    def __init__(self, restaurant_manager_repository: RestaurantManagerRepository):
        self.restaurant_manager_repository = restaurant_manager_repository

    def get_restaurant_manager(self, email: str) -> RestaurantManagerReading:
        manager = self.restaurant_manager_repository.get_restaurant_manager(email)

        if manager is None:
            raise RestaurantManagerNotFound(email)

        return manager

    def assign_restaurant(self, email: str, restaurant_id: str) -> RestaurantManagerReading:
        manager = self.get_restaurant_manager(email)

        if manager.restaurant_id is not None:
            raise RestaurantAlreadyAssigned(email)

        updated_manager = self.restaurant_manager_repository.assign_restaurant(email, restaurant_id)

        if updated_manager is None:
            raise RestaurantManagerNotFound(email)

        return updated_manager
