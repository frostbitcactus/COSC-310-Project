from fastapi import APIRouter, Depends, HTTPException, Path

from app.core.config import get_menu_items_path, get_restaurants_path
from app.repositories.menu_item_write_repository import MenuItemWriteRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItemReading, MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating
from app.services.menu_item_write_service import (
    InvalidMenuCategoryError, MenuItemIdConflictError, MenuItemNotFoundError,
    MenuItemWriteService,
)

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
             responses={404: {"description": "Restaurant not found"},
                                         422: {"description": "Invalid item or category"},
                                         503: {"description": "Unique ID could not be allocated"}})
def create_menu_item(data: MenuItemWriting,
                     restaurant_id: str = Path(description="ID of the restaurant receiving the item."),
                     service: MenuItemWriteService = Depends(get_menu_item_write_service)):
    try:
        return service.create_menu_item(restaurant_id, data)
    except MenuItemNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except InvalidMenuCategoryError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except MenuItemIdConflictError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@router.patch("/restaurants/{restaurant_id}/menu/{item_id}", response_model=MenuItemReading,
              summary="Update a menu item",
              description="Change only supplied fields on an item belonging to the restaurant. Keep its ID and restaurant association. Reject explicit nulls and categories outside the restaurant's menu categories.",
              responses={404: {"description": "Restaurant or item not found"},
                         422: {"description": "Invalid update or category"}})
def update_menu_item(data: MenuItemUpdating,
                     restaurant_id: str = Path(description="ID of the restaurant that owns the item."),
                     item_id: str = Path(description="ID of the menu item to update."),
                     service: MenuItemWriteService = Depends(get_menu_item_write_service)):
    try:
        return service.update_menu_item(restaurant_id, item_id, data)
    except MenuItemNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except InvalidMenuCategoryError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
