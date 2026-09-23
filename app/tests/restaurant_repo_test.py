import json
from app.schemas.restaurant_schema import RestaurantCreate
from app.repositories.restaurant_repo import RestaurantRepository


def test_create_restaurant(tmp_path):
    test_json =  tmp_path / "restaurant.json"
    test_json.write_text("[]")

    repository = RestaurantRepository(str(test_json))

    restaurant_data = repository.create_restaurant(
            RestaurantCreate
                (
                    name = "Golden Dragon",
                    cuisine = "Chinese",
                    rating = 4.6,
                    review_count = 218,
                    delivery_time_min = 30,
                    delivery_time_max = 45,
                    delivery_fee= 10.0,
                    order_min_allowed_to_deliver = 20,
                    address = "23 Grant Ave, San Francisco, CA 94108",
                    menu_categories = ["Dim Sum", "Mains", "Dessert"]
                )
            )
    data = json.loads(test_json.read_text())
    assert len(data) == 1
    assert data[0]["name"] == "Golden Dragon"
    assert restaurant_data.name == "Golden Dragon"

def test_get_all_restaurant(tmp_path):

    repository = RestaurantRepository(str("app/data/restaurants.json"))

    restaurant_data : list[dict] =  repository.get_restaurants()    

    test_json =  tmp_path / "restaurant.json"

    with open(test_json,'w') as file:
        json.dump(restaurant_data, file, indent= 4)    

    
