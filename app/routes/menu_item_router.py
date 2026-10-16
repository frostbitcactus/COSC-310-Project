from fastapi import APIRouter, HTTPException, Path

from app.core.config import get_menu_items_path, get_restaurants_path
from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItemReading
from app.services.menu_item_read_service import (
    MenuItemNotFoundError,
    MenuItemReadService,
    RestaurantNotFoundError,
)


router = APIRouter(tags=["Menu"])


def _menu_item_read_service() -> MenuItemReadService:
    return MenuItemReadService(
        MenuItemReadRepository(get_menu_items_path()),
        RestaurantRepository(get_restaurants_path()),
    )


@router.get(
    "/restaurants/{restaurant_id}/menu",
    response_model=list[MenuItemReading],
    summary="Get a restaurant's menu",
    description=(
        "Returns every menu item belonging to the restaurant, including unavailable items, "
        "with the discounted price calculated from the original price and discount fraction. "
        "An existing restaurant with no menu items returns an empty list."
    ),
    responses={
        404: {
            "description": "No restaurant exists with this ID.",
            "content": {"application/json": {"example": {"detail": "Restaurant not found"}}},
        },
    },
)
def get_menu(
    restaurant_id: str = Path(description="ID of the restaurant whose menu to return, e.g. rest-69dccb8159c94eb."),
) -> list[MenuItemReading]:
    try:
        return _menu_item_read_service().get_menu(restaurant_id)
    except RestaurantNotFoundError:
        raise HTTPException(status_code=404, detail="Restaurant not found")


@router.get(
    "/restaurants/{restaurant_id}/menu/{item_id}",
    response_model=MenuItemReading,
    summary="Get one menu item",
    description=(
        "Returns a single menu item with its calculated discounted price. "
        "The item must belong to the restaurant in the URL; an item from another restaurant is not found."
    ),
    responses={
        404: {
            "description": "No restaurant exists with this ID, or the restaurant has no menu item with this ID.",
            "content": {
                "application/json": {
                    "examples": {
                        "restaurant": {"value": {"detail": "Restaurant not found"}},
                        "item": {"value": {"detail": "Menu item not found"}},
                    }
                }
            },
        },
    },
)
def get_menu_item(
    restaurant_id: str = Path(description="ID of the restaurant the item belongs to, e.g. rest-69dccb8159c94eb."),
    item_id: str = Path(description="ID of the menu item to return, e.g. menu-8bad2fa32f89415."),
) -> MenuItemReading:
    try:
        return _menu_item_read_service().get_menu_item(restaurant_id, item_id)
    except RestaurantNotFoundError:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    except MenuItemNotFoundError:
        raise HTTPException(status_code=404, detail="Menu item not found")
