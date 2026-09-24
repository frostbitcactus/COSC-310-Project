from app.services.restaurant_services import RestaurantService
from app.schemas.restaurant_schema import RestaurantRead

def test_get_restaurants():
    restaurants = RestaurantService().get_restaurants()

    assert len(restaurants) != 0
    assert restaurants[0].restaurant_id == 1

def test_get_restaurant_by_id():
    restaurant =  RestaurantService().get_restaurant_by_id(2)

    assert restaurant != None
    assert restaurant.restaurant_id == 2
