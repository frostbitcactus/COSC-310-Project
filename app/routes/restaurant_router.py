from fastapi import APIRouter, HTTPException, Path, Query, Depends, Header
from app.services.restauraunt_service import RestaurantService # Not sure why Restaurant Service file is misspelled
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import Restaurant, RestaurantReading, RestaurantWriting, RestaurantUpdating
from app.core.config import get_restaurants_path

from app.repositories.restaurant_manager_repository import RestaurantManagerRepository
from app.schemas.restaurant_manager import RestaurantManagerReading
from app.services.restaurant_manager_permission_service import RestaurantManagerPermissionService, RestaurantAuthenticationRequired, RestaurantPermissionDenied
from app.services.restaurant_manager_service import RestaurantManagerService, RestaurantManagerNotFound, RestaurantAlreadyAssigned
from app.core.config import get_restaurant_managers_path

router = APIRouter(tags=["Restaurants"])

def _get_restaurant_service() -> RestaurantService:
    return RestaurantService(RestaurantRepository(get_restaurants_path()))

def _restaurant_manager_service() -> RestaurantManagerService:
    return RestaurantManagerService(RestaurantManagerRepository(get_restaurant_managers_path()))

def _restaurant_manager_permission_service() -> RestaurantManagerPermissionService:
    return RestaurantManagerPermissionService()

"""Temporary authentication waiting for P1's official authentication implementation.
   Delete VALID_RESTAURANT_MANAGER_EMAILS once P1 implements authentication.
"""

VALID_RESTAURANT_MANAGER_EMAILS: set[str] = {
    "noah.lindqvist.yeg@gmail.com",
    "maya.deschamps.bc@gmail.com"
}

"""Temporary authentication waiting for P1's official authentication implementation
    Change function definition of get_current_restaurant_manager_email once P1 implemented their part"""
def get_current_restaurant_manager_email(
    current_user_email: str | None = Header(
        default=None,
        alias="Current-User-Email",
        description="Temporary logged-in restaurant manager email for testing"
    )
) -> str:

    if not current_user_email:
        raise HTTPException(status_code=401, detail="Authentication credentials were not provided.")

    if current_user_email.lower() not in VALID_RESTAURANT_MANAGER_EMAILS:
        raise HTTPException(status_code=401, detail="Invalid user credentials.")

    return current_user_email.lower()

def _get_current_restaurant_manager(current_user_email: str = Depends(get_current_restaurant_manager_email)) -> RestaurantManagerReading:
    try:
        restaurant_manager = _restaurant_manager_service().get_restaurant_manager(current_user_email)

    except RestaurantManagerNotFound:
        raise HTTPException(status_code=401, detail="Invalid user credentials.")

    if restaurant_manager.role != "restaurant_manager":
        raise HTTPException(status_code=403, detail="Only restaurant managers can perform this action.")

    return restaurant_manager

@router.get(
    "/restaurants", response_model=list[RestaurantReading],
    summary="List and filter restaurants",
    description="List restaurants using optional filters. Both filters apply when supplied together. No matches returns an empty list.",
)
def get_restaurants(
    name: str | None = Query(default=None, description="Match part of a restaurant name, ignoring case."),
    cuisine: str | None = Query(default=None, description="Match a complete cuisine name, ignoring case.")
):
    service : RestaurantService = _get_restaurant_service()

    return service.get_all_restaurants(
        name=name,
        cuisine=cuisine
    )

@router.get(
    "/restaurants/{restaurant_id}", response_model=RestaurantReading,
    summary="Get one restaurant", description="Return the restaurant matching the supplied ID.",
    responses={404: {"description": "Restaurant not found"}},
)
def get_restaurant(restaurant_id: str = Path(description="ID of the restaurant to retrieve.")):
    restaurant = _get_restaurant_service().get_restaurant_by_id(restaurant_id)

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    return restaurant

@router.post(
    "/restaurants", response_model=RestaurantReading, status_code=201,
    summary="Create a restaurant",
    description="Save a restaurant with a server-generated ID and return the saved record.",
    responses={
        401: {"description": "Authentication required"},
        403: {"description": "Restaurant Manager is not allowed to create another restaurant"},
        422: {"description": "Restaurant input does not satisfy the request schema"},
        404: {"description": "Restaurant manager not found."}
    }
)
def create_restaurant(restaurant_data : RestaurantWriting, current_manager: RestaurantManagerReading = Depends(_get_current_restaurant_manager)) -> RestaurantReading:
    permission_service : RestaurantManagerPermissionService = _restaurant_manager_permission_service()

    try:
        permission_service.authorize_create_restaurant(current_manager)

    except RestaurantAuthenticationRequired as error:
        raise HTTPException(status_code=401, detail=str(error))

    except RestaurantPermissionDenied as error:
        raise HTTPException(status_code=403, detail=str(error))

    service : RestaurantService = _get_restaurant_service()
    restaurant = service.create_restaurant(restaurant_data)

    if restaurant is None:
          raise HTTPException(status_code=422, detail="Restaurant Data is not valid to create a Restaurant")

    try:
        _restaurant_manager_service().assign_restaurant(current_manager.email, restaurant.id)

    except RestaurantAlreadyAssigned as error:
        raise HTTPException(status_code=403, detail=str(error))

    except RestaurantManagerNotFound:
        raise HTTPException(status_code=404, detail="Restaurant manager not found.")
    
    return restaurant

@router.patch(
    "/restaurants/{restaurant_id}", response_model=RestaurantReading,
    summary="Update a restaurant",
    description="Change the supplied restaurant fields. Fields omitted from the request stay unchanged. Reject explicit null values and removal of categories still used by menu items.",
    responses={400: {"description": "A required field is null or a removed category is still used by menu items"},
               401: {"description": "Authentication required"},
               403: {"description": "Restaurant Manager cannot update a restaurant they do not own"},
               404: {"description": "Restaurant not found"},
               422: {"description": "Restaurant input does not satisfy the request schema"}},
)
def update_restaurant(restaurant_data: RestaurantUpdating, restaurant_id: str = Path(description="ID of the restaurant to update."), current_manager: RestaurantManagerReading = Depends(_get_current_restaurant_manager)) -> RestaurantReading:
    permission_service : RestaurantManagerPermissionService = _restaurant_manager_permission_service()
    
    try:
        permission_service.authorize_update_restaurant(current_manager, restaurant_id)

    except RestaurantAuthenticationRequired as error:
        raise HTTPException(status_code=401, detail=str(error))

    except RestaurantPermissionDenied as error:
        raise HTTPException(status_code=403, detail=str(error))

    service : RestaurantService = _get_restaurant_service()

    try:
        restaurant = service.update_restaurant(restaurant_id, restaurant_data)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant is not found")

    return restaurant 
    



