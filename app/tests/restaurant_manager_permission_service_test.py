
import pytest
from app.services.restaurant_manager_permission_service import RestaurantManagerPermissionService, RestaurantAuthenticationRequired, RestaurantPermissionDenied
from app.schemas.users import UserReading

@pytest.fixture
def service() -> RestaurantManagerPermissionService:
    return RestaurantManagerPermissionService()

@pytest.fixture
def restaurant_manager(fake_user) -> UserReading:
    return fake_user("restaurant_manager", restaurant_id="rest-69dccb8159c94eb")

def test_authorize_create_restaurant(service, restaurant_manager):
    restaurant_manager.restaurant_id = None
    service.authorize_create_restaurant(restaurant_manager)

def test_authorize_create_restaurant_not_authenticated(service):
    with pytest.raises(RestaurantAuthenticationRequired):
        service.authorize_create_restaurant(None)

def test_authorize_create_restaurant_inactive(service, restaurant_manager):
    restaurant_manager.active = False

    with pytest.raises(RestaurantPermissionDenied):
        service.authorize_create_restaurant(restaurant_manager)

def test_authorize_create_restaurant_wrong_role(service, restaurant_manager):
    restaurant_manager.role = "customer"

    with pytest.raises(RestaurantPermissionDenied):
        service.authorize_create_restaurant(restaurant_manager)

def test_authorize_create_restaurant_already_assigned(service, restaurant_manager):
    with pytest.raises(RestaurantPermissionDenied):
        service.authorize_create_restaurant(restaurant_manager)

def test_authorize_update_restaurant(service, restaurant_manager):
    service.authorize_update_restaurant(restaurant_manager, "rest-69dccb8159c94eb")

def test_authorize_update_restaurant_not_authenticated(service):
    with pytest.raises(RestaurantAuthenticationRequired):
        service.authorize_update_restaurant(None, "rest-69dccb8159c94eb")

def test_authorize_update_restaurant_wrong_role(service, restaurant_manager):
    restaurant_manager.role = "customer"

    with pytest.raises(RestaurantPermissionDenied):
        service.authorize_update_restaurant(restaurant_manager, "rest-69dccb8159c94eb")

def test_authorize_update_restaurant_not_owner(service, restaurant_manager):
    with pytest.raises(RestaurantPermissionDenied):
        service.authorize_update_restaurant(restaurant_manager,"rest-12512ce6e8ed402")
