import json

import pytest
from pydantic import ValidationError

from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import RestaurantReading, RestaurantUpdating, RestaurantWriting

def test_get_all_restaurants_repository(tmp_path):
    test_json = tmp_path / "restaurants.json"

    restaurants : list[dict]= [{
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

def test_update_restaurant_name_only_repository(tmp_path):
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
    }
    restaurants_with_schema : RestaurantReading | None = repository.update_restaurant("rest-69dccb8159c94eb", RestaurantUpdating(**restaurant))

    assert restaurants_with_schema is not None
    assert restaurants_with_schema.id == "rest-69dccb8159c94eb"
    assert restaurants_with_schema.address ==  "901 Columbus Ave, San Francisco, CA 94133"
    assert restaurants_with_schema.name ==  "Mama Nila's Pizza"


@pytest.fixture
def restaurant_record() -> dict:
    return {
        "id": "rest-69dccb8159c94eb",
        "name": "Mama Rosa's Pizza",
        "cuisine": "Italian",
        "rating": 4.8,
        "review_count": 342,
        "delivery_time_min": 25,
        "delivery_time_max": 35,
        "delivery_fee": 2.99,
        "order_min_allowed_to_deliver": 15,
        "address": "901 Columbus Ave, San Francisco, CA 94133",
        "menu_categories": ["Pizza", "Pasta", "Dessert", "Starters"],
    }


def test_restaurant_accepts_valid_id(restaurant_record):
    restaurant = RestaurantReading(**restaurant_record)

    assert restaurant.id == "rest-69dccb8159c94eb"


@pytest.mark.parametrize(
    "restaurant_id",
    [
        "menu-69dccb8159c94eb",    # wrong prefix
        "rest-69dccb8159c94e",     # 14 hex characters
        "rest-69dccb8159c94ebb",   # 16 hex characters
        "rest-69DCCB8159C94EB",    # uppercase hex
        "rest-69dccb8159c94eg",    # non-hex character
        "xrest-69dccb8159c94eb",   # text before the ID
        "rest-69dccb8159c94eb/x",  # text after the ID
        "rest-001",
    ],
)
def test_restaurant_rejects_invalid_id(restaurant_record, restaurant_id):
    with pytest.raises(ValidationError) as error:
        RestaurantReading(**{**restaurant_record, "id": restaurant_id})

    assert error.value.errors()[0]["type"] == "string_pattern_mismatch"
    assert error.value.errors()[0]["loc"] == ("id",)
