from app.services.restauraunt_service import RestaurantService
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import Restaurant

restaurant_data : RestaurantRepository = RestaurantRepository("data/restaurants.json")

def test_get_all_restaurants():
    restaurants : list[Restaurant]   = RestaurantService(restaurant_data).get_all_restaurants()

    assert len(restaurants) == 2


def test_failure_get_all_restaurants():
    restaurants : list[Restaurant]   = RestaurantService(restaurant_data).get_all_restaurants()

    assert len(restaurants) == 0
    

def test_get_restaurant_by_id():
    restaurant : Restaurant | None =   RestaurantService(restaurant_data).get_restaurant_by_id("rest-002")
    
    assert restaurant is not None
    assert restaurant.id == "rest-002"

