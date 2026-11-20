from fastapi import APIRouter, Depends, HTTPException, Path, Header

from app.core.config import get_menu_items_path, get_restaurants_path, get_restaurant_managers_path
from app.repositories.menu_item_write_repository import MenuItemWriteRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItemReading, MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating
from app.services.menu_item_write_service import (
    InvalidMenuCategoryError, MenuItemIdConflictError, MenuItemNotFoundError,
    MenuItemWriteService,
)

from app.services.menu_item_read_service import MenuItemReadService, MenuItemReadRepository

from app.repositories.restaurant_manager_repository import RestaurantManagerRepository
from app.services.restaurant_manager_service import RestaurantManagerService, RestaurantManagerNotFound
from app.services.restaurant_manager_permission_service import RestaurantManagerPermissionService, RestaurantAuthenticationRequired, RestaurantPermissionDenied
from app.schemas.restaurant_manager import RestaurantManagerReading

def _menu_item_read_service() -> MenuItemReadService:
    return MenuItemReadService(MenuItemReadRepository(get_menu_items_path()), RestaurantRepository(get_restaurants_path()))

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

router = APIRouter(tags=["Menu"])

def get_menu_item_write_service() -> MenuItemWriteService:
    return MenuItemWriteService(
        MenuItemWriteRepository(get_menu_items_path()),
        RestaurantRepository(get_restaurants_path()),
    )


@router.post("/restaurants/{restaurant_id}/menu", response_model=MenuItemReading,
             status_code=201,
             summary="Add a menu item",
             description="Save an item under an existing restaurant and one of its categories. The server assigns its ID and calculates discount values in the response.",
             responses={
                        401: {"description": "Authentication required"},
                        403: {"description": "Restaurant Manager cannot update a restaurant they do not own"},
                        404: {"description": "Restaurant not found"},
                        422: {"description": "Invalid item or category"},
                        503: {"description": "Unique ID could not be allocated"}})
def create_menu_item(data: MenuItemWriting,
                     restaurant_id: str = Path(description="ID of the restaurant receiving the item."),
                     service: MenuItemWriteService = Depends(get_menu_item_write_service),
                     current_manager: RestaurantManagerReading = Depends(_get_current_restaurant_manager)):

    permission_service : RestaurantManagerPermissionService = _restaurant_manager_permission_service()

    try:
        if not service._get_restaurant(restaurant_id):
            raise HTTPException(status_code=404, detail="Restaurant not found")
        
        permission_service.authorize_update_restaurant(current_manager, restaurant_id)
        return service.create_menu_item(restaurant_id, data)

    except RestaurantAuthenticationRequired as error:
        raise HTTPException(status_code=401, detail=str(error))

    except RestaurantPermissionDenied as error:
        raise HTTPException(status_code=403, detail=str(error))
  
    except MenuItemNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except InvalidMenuCategoryError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except MenuItemIdConflictError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@router.patch("/restaurants/{restaurant_id}/menu/{item_id}", response_model=MenuItemReading,
              summary="Update a menu item",
              description="Change only supplied fields on an item belonging to the restaurant. Keep its ID and restaurant association. Reject explicit nulls and categories outside the restaurant's menu categories.",
              responses={
                        401: {"description": "Authentication required"},
                        403: {"description": "Restaurant Manager cannot update a restaurant they do not own"},
                        404: {"description": "Restaurant or item not found"},
                        422: {"description": "Invalid update or category"}})
def update_menu_item(data: MenuItemUpdating,
                     restaurant_id: str = Path(description="ID of the restaurant that owns the item."),
                     item_id: str = Path(description="ID of the menu item to update."),
                     service: MenuItemWriteService = Depends(get_menu_item_write_service),current_manager: RestaurantManagerReading = Depends(_get_current_restaurant_manager)):

    permission_service : RestaurantManagerPermissionService = _restaurant_manager_permission_service()


    try:
        if not service._get_restaurant(restaurant_id):
            raise HTTPException(status_code=404, detail="Restaurant not found")

        if not _menu_item_read_service().get_menu(restaurant_id):
            raise HTTPException(status_code=404, detail="Menu item not found")

        permission_service.authorize_update_restaurant(current_manager, restaurant_id)
        return service.update_menu_item(restaurant_id, item_id, data)

    except RestaurantAuthenticationRequired as error:
        raise HTTPException(status_code=401, detail=str(error))
    
    except RestaurantPermissionDenied as error:
        raise HTTPException(status_code=403, detail=str(error))
    
    except MenuItemNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except InvalidMenuCategoryError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
