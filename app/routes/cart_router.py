from app.services.cart_response_service import CartResponseService
from fastapi import APIRouter, Depends, HTTPException, Path
from app.core.config import get_cart_path, get_menu_items_path, get_restaurants_path, get_users_path
from app.repositories.cart_repository import CartRepository
from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.repositories.user_repository import UserRepository
from app.routes.auth_router import get_active_customer
from app.schemas.cart import CartAddRequest, CartResponse, CartStored
from app.schemas.users import UserReading
from app.services.cart_service import CartRuleError, CartService
from app.services.menu_item_read_service import (
    MenuItemNotFoundError,
    MenuItemUnavailableError,
    MenuItemUnavailableError,
    MenuItemReadService,
    RestaurantNotFoundError,
)

router = APIRouter(prefix="/cart", tags=["Cart"])


class CustomerReader:

    def is_active(self, customer_email: str) -> bool:
        user = UserRepository(get_users_path()).get_by_email(customer_email)
        return user is not None and user.active and (user.role == "customer")


class MenuItemReader:

    def __init__(self):
        self.service = MenuItemReadService(
            MenuItemReadRepository(get_menu_items_path()), RestaurantRepository(get_restaurants_path())
        )

    def get_orderable_item(self, restaurant_id: str, menu_item_id: str):
        try:
            item = self.service.get_orderable_menu_item(restaurant_id, menu_item_id)
        except (
            MenuItemNotFoundError,
            MenuItemUnavailableError,
            MenuItemUnavailableError,
            RestaurantNotFoundError,
        ):
            return None
        return item


def _service() -> CartService:
    return CartService(CartRepository(get_cart_path()), CustomerReader(), MenuItemReader())


@router.get(
    "",
    response_model=CartResponse,
    summary="Get the signed-in customer's active cart",
    description="Return the active cart for the authenticated customer.",
    responses={
        401: {"description": "The customer is not authenticated."},
        404: {"description": "The customer has no active cart."},
    },
)
def get_cart(current_user: UserReading = Depends(get_active_customer)):
    cart = _service().get_cart(current_user.email)
    if cart is None:
        raise HTTPException(status_code=404, detail="Active cart not found")
    return _cart_response(cart)


@router.post(
    "/items",
    response_model=CartResponse,
    status_code=201,
    summary="Add a menu item to the active cart",
    description="Add an orderable menu item or increase its quantity for the authenticated customer.",
    responses={
        401: {"description": "The customer is not authenticated."},
        422: {"description": "The quantity or menu item is invalid."},
    },
)
def add_cart_item(request: CartAddRequest, current_user: UserReading = Depends(get_active_customer)):
    try:
        cart = _service().add_item(
            current_user.email, request.restaurant_id, request.menu_item_id, request.quantity
        )
        return _cart_response(cart)
    except CartRuleError as error:
        raise HTTPException(status_code=422, detail=str(error))


def _cart_response(cart: CartStored) -> CartResponse:
    return CartResponseService(
        MenuItemReadRepository(get_menu_items_path()), RestaurantRepository(get_restaurants_path())
    ).build(cart)
