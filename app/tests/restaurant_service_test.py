from pathlib import Path

import pytest, json

from app.core.config import get_restaurants_path
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import Restaurant, RestaurantReading, RestaurantUpdating, RestaurantWriting
from app.services.restauraunt_service import RestaurantService # Not sure why Restaurant Service file is wrongly spelled 


def _create_restaurant_repository() -> list[dict]:
    restaurant = [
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
    }]
    return restaurant

def test_get_all_restaurants_service(tmp_path):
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

    service = RestaurantService(repository)
    restaurants_service_with_schema : list[RestaurantReading] | None = []
    restaurants_service_with_schema = service.get_all_restaurants()

    assert  restaurants_service_with_schema is not None
    assert len( restaurants_with_schema) == 2
    assert  restaurants_service_with_schema[0].id == "rest-69dccb8159c94eb"
    assert   restaurants_service_with_schema[1].id == "rest-12512ce6e8ed402"

def test_failure_get_all_restaurants_service(tmp_path):
    test_json: Path = tmp_path / "restaurants.json"
    test_json.write_text('["not a restaurant"]')

    repository = RestaurantRepository(str(test_json))

    with pytest.raises(TypeError):
        RestaurantService(repository).get_all_restaurants()


def test_get_restaurant_by_id_service(tmp_path):
    test_json : Path = tmp_path / "restaurants.json"
    restaurant_data : list[dict] = _create_restaurant_repository() 

    with open(test_json, "w") as file:
            json.dump(restaurant_data, file, indent = 4)
    repository = RestaurantRepository(str(test_json))

    restaurant: RestaurantReading | None = RestaurantService(repository).get_restaurant_by_id("rest-69dccb8159c94eb")

    assert restaurant is not None
    assert restaurant.id == "rest-69dccb8159c94eb"

def test_create_restaurant_service(tmp_path):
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
    service = RestaurantService(repository)
    restaurants_with_schema : RestaurantReading | None = service.create_restaurant(RestaurantWriting(**restaurant))

    assert restaurants_with_schema is not None
    assert "rest-" in restaurants_with_schema.id
    assert len("rest-69dccb8159c94eb")  == len(restaurants_with_schema.id)
    assert restaurants_with_schema.address ==  "901 Columbus Ave, San Francisco, CA 94133"

def test_update_restaurant_service(tmp_path):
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
    assert restaurants_with_schema[0].id == "rest-69dccb8159c94eb"
    assert restaurants_with_schema[1].id == "rest-12512ce6e8ed402"
    assert restaurants_with_schema[0].name == "Mama Rosa's Pizza"
    assert restaurants_with_schema[0].address == "901 Columbus Ave, San Francisco, CA 94133"

    updated_restaurant : dict = {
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

    service = RestaurantService(repository)
    restaurants_service_with_schema : RestaurantReading | None = service.update_restaurant("rest-69dccb8159c94eb", RestaurantUpdating(**updated_restaurant))
   
    assert restaurants_service_with_schema is not None
    assert restaurants_service_with_schema.id == "rest-69dccb8159c94eb"
    assert restaurants_service_with_schema.name == "Mama Nila's Pizza"
    assert restaurants_service_with_schema.address == "901 Clement Ave, San Francisco, CA 94133"

def test_update_restaurant_name_only_service(tmp_path):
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

    updated_restaurant : dict = {
        "name" : "Mama Nila's Pizza",
    }

    service = RestaurantService(repository)
    restaurants_service_with_schema : RestaurantReading | None = service.update_restaurant("rest-69dccb8159c94eb", RestaurantUpdating(**updated_restaurant))

    assert restaurants_service_with_schema is not None
    assert restaurants_service_with_schema.id == "rest-69dccb8159c94eb"
    assert restaurants_service_with_schema.address ==  "901 Columbus Ave, San Francisco, CA 94133"
    assert restaurants_service_with_schema.name ==  "Mama Nila's Pizza"
