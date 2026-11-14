import json

from app.schemas.restaurant_manager import RestaurantManagerReading
from app.repositories.restaurant_manager_repository import RestaurantManagerRepository


def test_get_restaurant_manager(restaurant_managers_path):
    repository : RestaurantManagerRepository = RestaurantManagerRepository(restaurant_managers_path)
    manager : RestaurantManagerReading | None = repository.get_restaurant_manager("noah.lindqvist.yeg@gmail.com")

    assert manager is not None
    assert manager.email == "noah.lindqvist.yeg@gmail.com"
    assert manager.full_name == "Noah Lindqvist"
    assert manager.restaurant_id == "rest-69dccb8159c94eb"

def test_get_restaurant_manager_not_found(restaurant_managers_path):
    repository : RestaurantManagerRepository = RestaurantManagerRepository(restaurant_managers_path)

    manager : RestaurantManagerReading | None = repository.get_restaurant_manager("unknown@gmail.com")

    assert manager is None

def test_assign_restaurant(restaurant_managers_path):
    with open(restaurant_managers_path, "r") as file:
        records = json.load(file)

    records[0]["restaurant_id"] = None

    with open(restaurant_managers_path, "w") as file:
        json.dump(records, file, indent=4)

    repository : RestaurantManagerRepository = RestaurantManagerRepository(restaurant_managers_path)
    manager : RestaurantManagerReading | None = repository.assign_restaurant("noah.lindqvist.yeg@gmail.com","rest-69dccb8159c94eb")

    assert manager is not None
    assert manager.restaurant_id == "rest-69dccb8159c94eb"

    with open(restaurant_managers_path, "r") as file:
        saved_records = json.load(file)

    assert saved_records[0]["restaurant_id"] == "rest-69dccb8159c94eb"


def test_assign_restaurant_when_manager_already_has_restaurant(restaurant_managers_path):
    repository : RestaurantManagerRepository = RestaurantManagerRepository(restaurant_managers_path)
    manager : RestaurantManagerReading | None = repository.assign_restaurant("noah.lindqvist.yeg@gmail.com", "rest-new123")
    
    assert manager is None

    with open(restaurant_managers_path, "r") as file:
        saved_records = json.load(file)

    assert saved_records[0]["restaurant_id"] == "rest-69dccb8159c94eb"


def test_assign_restaurant_manager_not_found(restaurant_managers_path):
    repository : RestaurantManagerRepository = RestaurantManagerRepository(restaurant_managers_path)
    manager : RestaurantManagerReading | None = repository.assign_restaurant("unknown@gmail.com","rest-69dccb8159c94eb")

    assert manager is None