from fastapi import APIRouter, Depends, HTTPException, Path

from app.core.config import get_menu_items_path, get_restaurants_path
from app.repositories.menu_item_repository import MenuItemRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import MenuItemReading, MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating
from app.routes.auth_router import get_current_restaurant_manager
from app.schemas.users import UserReading
from app.services.restaurant_manager_permission_service import (
    RestaurantManagerPermissionService, RestaurantPermissionDenied,
)
from app.services.menu_item_service import (
    InvalidMenuCategoryError,
    MenuItemIdConflictError,
    MenuItemNotFoundError,
    MenuItemService,
    RestaurantNotFoundError,
)


router = APIRouter(tags=["Menu"])


def get_menu_item_service() -> MenuItemService:
    return MenuItemService(
        MenuItemRepository(get_menu_items_path()),
        RestaurantRepository(get_restaurants_path()),
    )


def require_menu_owner(
    restaurant_id: str = Path(description="ID of the restaurant whose menu is being changed."),
    manager: UserReading = Depends(get_current_restaurant_manager),
    service: MenuItemService = Depends(get_menu_item_service),
) -> None:
    if service.restaurant_repository.get_by_id(restaurant_id) is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    try:
        RestaurantManagerPermissionService().authorize_update_restaurant(manager, restaurant_id)
    except RestaurantPermissionDenied as error:
        raise HTTPException(status_code=403, detail=str(error)) from error


def _not_found(error: LookupError) -> HTTPException:
    if isinstance(error, RestaurantNotFoundError):
        return HTTPException(status_code=404, detail="Restaurant not found")
    return HTTPException(status_code=404, detail="Menu item not found")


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
    service: MenuItemService = Depends(get_menu_item_service),
) -> list[MenuItemReading]:
    try:
        return service.get_menu(restaurant_id)
    except RestaurantNotFoundError as error:
        raise _not_found(error) from error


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
    service: MenuItemService = Depends(get_menu_item_service),
) -> MenuItemReading:
    try:
        return service.get_menu_item(restaurant_id, item_id)
    except (RestaurantNotFoundError, MenuItemNotFoundError) as error:
        raise _not_found(error) from error


@router.post(
    "/restaurants/{restaurant_id}/menu",
    response_model=MenuItemReading,
    status_code=201,
    summary="Add a menu item",
    dependencies=[Depends(require_menu_owner)],
    description=(
        "Save an item under an existing restaurant and one of its categories. "
        "The server assigns its ID and calculates discount values in the response."
    ),
    responses={
        401: {"description": "Sign-in required"},
        403: {"description": "Only the restaurant owner may change its menu"},
        404: {"description": "Restaurant not found"},
        422: {"description": "Invalid item or category"},
        503: {"description": "Unique ID could not be allocated"},
    },
)
def create_menu_item(
    data: MenuItemWriting,
    restaurant_id: str = Path(description="ID of the restaurant receiving the item."),
    service: MenuItemService = Depends(get_menu_item_service),
) -> MenuItemReading:
    try:
        return service.create_menu_item(restaurant_id, data)
    except RestaurantNotFoundError as error:
        raise _not_found(error) from error
    except InvalidMenuCategoryError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except MenuItemIdConflictError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@router.patch(
    "/restaurants/{restaurant_id}/menu/{item_id}",
    response_model=MenuItemReading,
    summary="Update a menu item",
    dependencies=[Depends(require_menu_owner)],
    description=(
        "Change only supplied fields on an item belonging to the restaurant. "
        "Keep its ID and restaurant association. "
        "Reject explicit nulls and categories outside the restaurant's menu categories."
    ),
    responses={
        401: {"description": "Sign-in required"},
        403: {"description": "Only the restaurant owner may change its menu"},
        404: {"description": "Restaurant or item not found"},
        422: {"description": "Invalid update or category"},
    },
)
def update_menu_item(
    data: MenuItemUpdating,
    restaurant_id: str = Path(description="ID of the restaurant that owns the item."),
    item_id: str = Path(description="ID of the menu item to update."),
    service: MenuItemService = Depends(get_menu_item_service),
) -> MenuItemReading:
    try:
        return service.update_menu_item(restaurant_id, item_id, data)
    except (RestaurantNotFoundError, MenuItemNotFoundError) as error:
        raise _not_found(error) from error
    except InvalidMenuCategoryError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
