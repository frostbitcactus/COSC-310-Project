from fastapi import APIRouter, Depends, HTTPException

from app.core.config import get_menu_items_path, get_restaurants_path
from app.repositories.menu_item_write_repository import MenuItemWriteRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItemReading, MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating
from app.services.menu_item_write_service import (
    InvalidMenuCategoryError, MenuItemIdConflictError, MenuItemNotFoundError,
    MenuItemWriteService,
)

router = APIRouter()


def get_menu_item_write_service() -> MenuItemWriteService:
    return MenuItemWriteService(
        MenuItemWriteRepository(get_menu_items_path()),
        RestaurantRepository(get_restaurants_path()),
    )


@router.post("/restaurants/{restaurant_id}/menu", response_model=MenuItemReading,
             status_code=201, responses={404: {"description": "Restaurant not found"},
                                         422: {"description": "Invalid item or category"},
                                         503: {"description": "Unique ID could not be allocated"}})
def create_menu_item(restaurant_id: str, data: MenuItemWriting,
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
              responses={404: {"description": "Restaurant or item not found"},
                         422: {"description": "Invalid update or category"}})
def update_menu_item(restaurant_id: str, item_id: str, data: MenuItemUpdating,
                     service: MenuItemWriteService = Depends(get_menu_item_write_service)):
    try:
        return service.update_menu_item(restaurant_id, item_id, data)
    except MenuItemNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except InvalidMenuCategoryError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
