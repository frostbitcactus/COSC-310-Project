
import json, pytest
from app.schemas.restaurant_manager import RestaurantManagerReading
from app.repositories.restaurant_manager_repository import RestaurantManagerRepository
from app.services.restaurant_manager_service import RestaurantManagerService, RestaurantManagerNotFound, RestaurantAlreadyAssigned

@pytest.fixture
def service(restaurant_managers_path) -> RestaurantManagerService:
    return RestaurantManagerService(RestaurantManagerRepository(restaurant_managers_path))

def test_get_restaurant_manager(service):
    manager : RestaurantManagerReading = service.get_restaurant_manager("noah.lindqvist.yeg@gmail.com")

    assert manager.email == "noah.lindqvist.yeg@gmail.com"
    assert manager.full_name == "Noah Lindqvist"
    assert manager.restaurant_id == "rest-69dccb8159c94eb"

def test_get_restaurant_manager_not_found(service):
    with pytest.raises(RestaurantManagerNotFound):
        service.get_restaurant_manager("unknown@gmail.com")

def test_assign_restaurant(service, restaurant_managers_path):
    with open(restaurant_managers_path, "r") as file:
        records = json.load(file)

    records[0]["restaurant_id"] = None

    with open(restaurant_managers_path, "w") as file:
        json.dump(records, file, indent=4)

    manager : RestaurantManagerReading = service.assign_restaurant("noah.lindqvist.yeg@gmail.com", "rest-69dccb8159c94eb")

    assert manager.email == "noah.lindqvist.yeg@gmail.com"
    assert manager.restaurant_id == "rest-69dccb8159c94eb"

    with open(restaurant_managers_path, "r") as file:
        saved_records = json.load(file)

    assert saved_records[0]["restaurant_id"] == "rest-69dccb8159c94eb"

def test_assign_restaurant_when_manager_already_has_restaurant(service):
    with pytest.raises(RestaurantAlreadyAssigned):
        service.assign_restaurant("noah.lindqvist.yeg@gmail.com", "rest-69dccb8159c94eb")

def test_assign_restaurant_manager_not_found(service):
    with pytest.raises(RestaurantManagerNotFound):
        service.assign_restaurant("unknown@gmail.com", "rest-69dccb8159c94eb")
