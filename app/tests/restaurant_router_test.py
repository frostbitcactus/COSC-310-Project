import pytest, json
from fastapi.testclient import TestClient

from app import main

@pytest.fixture(autouse = True)
def test_client_writing_updating(tmp_path, monkeypatch, restaurant_managers_path):
    restaurants_json = tmp_path / "restaurants.json"
    menu_item_json = tmp_path / "menu_items.json"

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

    menu_items : list[dict] = [
        {
            "id" : "menu-8bad2fa32f89415",
            "restaurant_id" : "rest-69dccb8159c94eb",
            "name" : "Margherita Pizza",
            "menu_category" : "Pizza",
            "original_price" : 18.50,
            "description" : "San Marzano tomatoes, fior di latte, fresh basil, extra-virgin olive oil",
            "discount_fraction" : 0.3,
            "picture_path" : "images/placeholder.png",
            "available": True
        },
    
        {
            "id" : "menu-ac06ed8937a24f5",
            "restaurant_id" : "rest-12512ce6e8ed402",
            "name" : "Tagliatelle Bolognese",
            "menu_category" : "Pasta",
            "original_price" : 22.00,
            "description" : "Slow-braised beef and pork ragù, egg pasta, Parmigiano-Reggiano",
            "discount_fraction" : 0.1,
            "picture_path" : "images/placeholder.png",
            "available": True
        }
        ]
    

    with open(restaurants_json, "w") as file:
        json.dump(restaurants, file, indent = 4)

    with open(menu_item_json, "w") as file:
            json.dump(menu_items, file, indent = 4)

    with open(restaurant_managers_path, "r") as file:
        managers = json.load(file)

    managers[0]["restaurant_id"] = None

    with open(restaurant_managers_path, "w") as file:
        json.dump(managers, file, indent=4)

    monkeypatch.setenv("RESTAURANTS_DATA_PATH", str(restaurants_json))

    monkeypatch.setenv("MENU_ITEMS_DATA_PATH", str(menu_item_json))
    monkeypatch.setenv("RESTAURANT_MANAGERS_DATA_PATH",str(restaurant_managers_path))

def _assign_manager_to_restaurant(restaurant_managers_path, restaurant_id: str):
    with open(restaurant_managers_path, "r") as file:
        managers = json.load(file)

    managers[0]["restaurant_id"] = restaurant_id

    with open(restaurant_managers_path, "w") as file:
        json.dump(managers, file, indent=4)

MANAGER_HEADERS = {"Current-User-Email": "noah.lindqvist.yeg@gmail.com"}
client = TestClient(main.app)

def _create_restaurant_dict() -> dict:
    restaurant = {
        "name" : "Nina E's Pizza",
        "cuisine" : "Italian",
        "rating" : 4.8,
        "review_count" : 12,
        "delivery_time_min" : 25,
        "delivery_time_max" : 35,
        "delivery_fee" : 2.99,
        "order_min_allowed_to_deliver" : 15,
        "address" : "901 Columbus Ave, San Francisco, CA 94133",
        "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
    }
    return restaurant

def test_get_restaurants():
    response = client.get("/restaurants")
    restaurants = response.json()

    assert response.status_code == 200
    assert isinstance(restaurants, list)
    assert len(restaurants) > 0
    assert "id" in restaurants[0]
    assert "name" in restaurants[0]

 
def test_get_restaurant():
    response = client.get("/restaurants/rest-69dccb8159c94eb")
    restaurant = response.json()

    assert response.status_code == 200

    assert "id" in restaurant
    assert "name" in restaurant

def test_get_health():
    response = client.get("/health")
    
    assert response.status_code == 200
    
def test_get_restaurant_not_found():
    response = client.get("/restaurants/rest-999")

    assert response.status_code == 404

def test_create_restaurants_router(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text("[]")
    
    response = client.post("/restaurants", json = {
        "name" : "Nina E's Pizza",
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
        headers=MANAGER_HEADERS
    )
    restaurant = response.json()

    assert response.status_code == 201
    assert "id" in restaurant
    assert "name" in restaurant
    assert restaurant["name"] == "Nina E's Pizza"

def test_update_restaurant_router():
    response = client.post("/restaurants", json = {
        "name" : "Nina E's Pizza",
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
        headers=MANAGER_HEADERS
    )
    restaurant = response.json()

    assert response.status_code == 201
    assert "id" in restaurant
    assert "name" in restaurant
    assert restaurant["name"] == "Nina E's Pizza"

    response = client.patch("/restaurants/" + restaurant["id"], json = {
            "name" : "Wang's Takeout",
            "cuisine" : "Chinese",
            "rating" : 1.8,
            "review_count" : 342,
            "delivery_time_min" : 25,
            "delivery_time_max" : 35,
            "delivery_fee" : 2.99,
            "order_min_allowed_to_deliver" : 15,
            "address" : "123 China Town, San Francisco, CA 94133",
            "menu_categories" : ["Beef", "Pasta", "Dessert", "Starters"]
            },
            headers=MANAGER_HEADERS
        )

    restaurant = response.json()
    assert response.status_code == 200
    assert "id" in restaurant
    assert "name" in restaurant
    assert restaurant["name"] == "Wang's Takeout"
    assert restaurant["rating"] == 1.8
    assert restaurant["address"] == "123 China Town, San Francisco, CA 94133"

def test_update_restaurant_name_only_router():
    response = client.post("/restaurants", json = {
        "name" : "Nina E's Pizza",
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
        headers=MANAGER_HEADERS
    )
    restaurant = response.json()

    assert response.status_code == 201
    assert "id" in restaurant
    assert "name" in restaurant
    assert restaurant["name"] == "Nina E's Pizza"

    response = client.patch("/restaurants/" + restaurant["id"], json = {
            "name" : "Wang's Takeout"
            },
            headers=MANAGER_HEADERS
        )

    restaurant = response.json()
    assert response.status_code == 200
    assert "id" in restaurant
    assert "name" in restaurant
    assert restaurant["name"] == "Wang's Takeout"

def test_create_restaurants_invalid_review_count_router(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text("[]")
    
    response = client.post("/restaurants", json = {
        "name" : "Nina E's Pizza",
        "cuisine" : "Italian",
        "rating" : 4.8,
        "review_count" : 12.5,
        "delivery_time_min" : 25,
        "delivery_time_max" : 35,
        "delivery_fee" : 2.99,
        "order_min_allowed_to_deliver" : 15,
        "address" : "901 Columbus Ave, San Francisco, CA 94133",
        "menu_categories" : ["Pizza", "Pasta", "Dessert", "Starters"]
        },
        headers=MANAGER_HEADERS
    )

    restaurant = response.json()
    assert response.status_code == 422
    assert "id" not in restaurant
    assert "name" not in restaurant
    assert isinstance(restaurant['detail'][0]['input'], float)

    if isinstance(restaurant['detail'][0]['input'], float):
        test_json.write_text(restaurant['detail'][0]['msg'])
        
    """
    The Format return by the JSON file
    {'detail': [
        {'type': 'int_from_float', 'loc': ['body', 'review_count'], 'msg': 'Input should be a valid integer, got a number with a fractional part', 'input': 12.5}
        ]
    }
    """

def test_update_restaurants_invalid_review_count_router():
    response = client.post("/restaurants", json = {
        "name" : "Nina E's Pizza",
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
        headers=MANAGER_HEADERS
    )
    restaurant = response.json()

    assert response.status_code == 201
    assert "id" in restaurant
    assert "name" in restaurant
    assert restaurant["name"] == "Nina E's Pizza"

    response = client.patch("/restaurants/" + restaurant["id"], json = {
            "review_count" : 123.2
            },
            headers=MANAGER_HEADERS
        )

    restaurant = response.json()
    assert response.status_code == 422

def test_update_restaurant_invalid_name_router():
    response = client.post("/restaurants", json = _create_restaurant_dict(), headers=MANAGER_HEADERS)
    restaurant = response.json()

    assert response.status_code == 201
    assert "id" in restaurant
    assert "name" in restaurant
    assert restaurant["name"] == "Nina E's Pizza"

    restaurant_id : str = restaurant["id"]

    response = client.patch(f"/restaurants/{restaurant_id}" , json = {
        "name" : None},
        headers=MANAGER_HEADERS
        )

    restaurant = response.json()

    assert response.status_code == 400
    assert restaurant["detail"] == "Restaurant name cannot be null."

    response = client.get(f"/restaurants/{restaurant_id}")
    restaurant = response.json()

    assert response.status_code == 200
    assert restaurant["name"] == "Nina E's Pizza"

def test_update_restaurant_invalid_cuisine_router():
    response = client.post("/restaurants", json = _create_restaurant_dict(), headers=MANAGER_HEADERS)
    restaurant = response.json()

    assert response.status_code == 201
    assert "id" in restaurant

    restaurant_id : str = restaurant["id"]

    response = client.patch(f"/restaurants/{restaurant_id}" , json = {
        "cuisine" : None
        },
        headers=MANAGER_HEADERS
        )

    restaurant = response.json()

    assert response.status_code == 400
    assert restaurant["detail"] == "Restaurant cuisine cannot be null."

    response = client.get(f"/restaurants/{restaurant_id}")
    restaurant = response.json()

    assert response.status_code == 200
    assert restaurant["cuisine"] == "Italian"


def test_update_restaurant_cannot_remove_category_in_use_router(restaurant_managers_path):
    _assign_manager_to_restaurant(restaurant_managers_path, "rest-69dccb8159c94eb")

    response = client.get("/restaurants/rest-69dccb8159c94eb")
    restaurant = response.json()

    assert response.status_code == 200
    assert "id" in restaurant
    assert "name" in restaurant

    restaurant_id : str = restaurant["id"]

    response = client.patch(f"/restaurants/{restaurant_id}" , json = {"menu_categories" : [],}, headers=MANAGER_HEADERS)

    assert response.status_code == 400

    response = client.get(f"/restaurants/{restaurant_id}")
    restaurant = response.json()

    assert response.status_code == 200
    assert restaurant["menu_categories"] == ["Pizza","Pasta","Dessert","Starters"]
def test_get_restaurants_by_name():
    response = client.get("/restaurants?name=mama")

    assert response.status_code == 200
    restaurants = response.json()
    assert len(restaurants) == 1
    assert restaurants[0]["name"] == "Mama Rosa's Pizza"


def test_get_restaurants_by_cuisine():
    response = client.get("/restaurants?cuisine=Italian")

    assert response.status_code == 200
    restaurants = response.json()
    assert len(restaurants) == 2
    assert all(r["cuisine"] == "Italian" for r in restaurants)


def test_get_restaurants_by_name_and_cuisine():
    response = client.get("/restaurants?name=mama&cuisine=Italian")

    assert response.status_code == 200
    restaurants = response.json()
    assert len(restaurants) == 1
    assert restaurants[0]["name"] == "Mama Rosa's Pizza"


def test_get_restaurants_no_matches():
    response = client.get("/restaurants?name=sushi")

    assert response.status_code == 200
    assert response.json() == []


def test_get_restaurants_invalid_query():
    response = client.get("/restaurants?name=123")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

