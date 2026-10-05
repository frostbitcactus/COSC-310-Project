import json

from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import RestaurantReading, RestaurantUpdating, RestaurantWriting


def test_get_all(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text(json.dumps([
        {
            "id": "rest-002",
            "name": "Chipotle",
            "cuisine": "Mexican",
            "address": "Kelowna, BC",
        }
    ]))

    repository = RestaurantRepository(str(test_json))
    restaurants = repository.get_all()

    assert len(restaurants) == 1
    assert restaurants[0].id == "rest-002"


def test_get_all_empty_file(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text("[]")

    repository = RestaurantRepository(str(test_json))

    assert repository.get_all() == []


def test_get_by_id(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text(json.dumps([
        {
            "id": "rest-002",
            "name": "Chipotle",
            "cuisine": "Mexican",
            "address": "Kelowna, BC",
        }
    ]))

    repository = RestaurantRepository(str(test_json))
    restaurant = repository.get_by_id("rest-002")

    assert restaurant is not None
    assert restaurant.id == "rest-002"


def test_get_by_id_missing(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text("[]")

    repository = RestaurantRepository(str(test_json))

    assert repository.get_by_id("missing-id") is None

"""
    Everything below line 60 are from the new schemas
"""

def test_get_all_restaurants_repository(tmp_path):
    test_json = tmp_path / "restaurants.json"

    restaurants : list[dict]= [
        {
            "id" : "rest-69dccb8159c94eb",
            "name" : "Mama Rosa's Pizza",
            "cuisine" : "Italian",
            "rating" : 4.8,
            "review_count" : 342,
            "delivery_time_min" : 25,
            "delivery_time_max" : 35,
            "delivery_fee" : 2.99,
            "order_min_allowed_to_deliver" : 15,
            "address" : "901 Columbus Ave, San Francisco, CA 94133",
            "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
        },
        {
            "id" : "rest-12512ce6e8ed402",
            "name" : " Rosa's Pizza",
            "cuisine" : "Italian",
            "rating" : 3.8,
            "review_count" : 342,
            "delivery_time_min" : 25,
            "delivery_time_max" : 35,
            "delivery_fee" : 2.99,
            "order_min_allowed_to_deliver" : 13,
            "address" : "333 Columbus Ave, San Francisco, CA 94133",
            "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
        }
        ]

    with open(test_json, "w") as file:
        json.dump(restaurants, file, indent = 4)

    restaurants_with_schema : list[RestaurantReading] = []
    repository = RestaurantRepository(str(test_json))
    restaurants_with_schema = repository.get_all_restaurants()
    
    assert len( restaurants_with_schema) == 2
    assert  restaurants_with_schema[0].id == "rest-69dccb8159c94eb"
    assert  restaurants_with_schema[1].id == "rest-12512ce6e8ed402"

def test_get_restaurant_by_id_repository(tmp_path):
    test_json = tmp_path / "restaurants.json"

    restaurants : list[dict]= [
        {
            "id" : "rest-69dccb8159c94eb",
            "name" : "Mama Rosa's Pizza",
            "cuisine" : "Italian",
            "rating" : 4.8,
            "review_count" : 342,
            "delivery_time_min" : 25,
            "delivery_time_max" : 35,
            "delivery_fee" : 2.99,
            "order_min_allowed_to_deliver" : 15,
            "address" : "901 Columbus Ave, San Francisco, CA 94133",
            "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
        },
        {
            "id" : "rest-12512ce6e8ed402",
            "name" : " Rosa's Pizza",
            "cuisine" : "Italian",
            "rating" : 3.8,
            "review_count" : 342,
            "delivery_time_min" : 25,
            "delivery_time_max" : 35,
            "delivery_fee" : 2.99,
            "order_min_allowed_to_deliver" : 13,
            "address" : "333 Columbus Ave, San Francisco, CA 94133",
            "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
        }
        ]

    with open(test_json, "w") as file:
        json.dump(restaurants, file, indent = 4)

    repository = RestaurantRepository(str(test_json))
    restaurants_with_schema : RestaurantReading | None = repository.get_restaurant_by_id("rest-69dccb8159c94eb")
    
    assert restaurants_with_schema is not None
    assert restaurants_with_schema.id == "rest-69dccb8159c94eb"
   
def test_create_restaurant_repository(tmp_path):
    test_json = tmp_path / "restaurants.json"

    restaurant : dict = {
            "name" : "Mama Rosa's Pizza",
            "cuisine" : "Italian",
            "rating" : 4.8,
            "review_count" : 342,
            "delivery_time_min" : 25,
            "delivery_time_max" : 35,
            "delivery_fee" : 2.99,
            "order_min_allowed_to_deliver" : 15,
            "address" : "901 Columbus Ave, San Francisco, CA 94133",
            "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
        }

    repository = RestaurantRepository(str(test_json))
    restaurants_with_schema : RestaurantReading | None = repository.create_restaurant("rest-69dccb8159c94eb", RestaurantWriting(**restaurant))
    
    assert restaurants_with_schema is not None
    assert restaurants_with_schema.id == "rest-69dccb8159c94eb"
    assert restaurants_with_schema.address ==  "901 Columbus Ave, San Francisco, CA 94133"
    

def test_update_restaurant_repository(tmp_path):
    test_json = tmp_path / "restaurants.json"

    restaurant : dict = {
            "name" : "Mama Rosa's Pizza",
            "cuisine" : "Italian",
            "rating" : 4.8,
            "review_count" : 342,
            "delivery_time_min" : 25,
            "delivery_time_max" : 35,
            "delivery_fee" : 2.99,
            "order_min_allowed_to_deliver" : 15,
            "address" : "901 Columbus Ave, San Francisco, CA 94133",
            "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
        }

    repository = RestaurantRepository(str(test_json))
    restaurants_with_schema : RestaurantReading | None = repository.create_restaurant("rest-69dccb8159c94eb", RestaurantWriting(**restaurant))
    
    assert restaurants_with_schema is not None
    assert restaurants_with_schema.id == "rest-69dccb8159c94eb"
    assert restaurants_with_schema.address ==  "901 Columbus Ave, San Francisco, CA 94133"


    restaurant : dict = {
                "name" : "Mama Nila's Pizza",
                "cuisine" : "Italian",
                "rating" : 4.8,
                "review_count" : 342,
                "delivery_time_min" : 25,
                "delivery_time_max" : 35,
                "delivery_fee" : 2.99,
                "order_min_allowed_to_deliver" : 15,
                "address" : "901 Clement Ave, San Francisco, CA 94133",
                "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
    }

    restaurants_with_schema : RestaurantReading | None = repository.update_restaurant("rest-69dccb8159c94eb", RestaurantUpdating(**restaurant))

    assert restaurants_with_schema is not None
    assert restaurants_with_schema.name == "Mama Nila's Pizza"
    assert restaurants_with_schema.id == "rest-69dccb8159c94eb"
    assert restaurants_with_schema.address ==  "901 Clement Ave, San Francisco, CA 94133"
