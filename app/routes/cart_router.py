from fastapi import APIRouter, Header, HTTPException, Query

from app.core.config import get_cart_path, get_menu_items_path, get_restaurants_path
from app.repositories.cart_repository import CartRepository
from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.cart import CartAddRequest, CartStored
from app.services.cart_service import CartRuleError, CartService
from app.services.menu_item_read_service import (
    MenuItemNotFoundError,
    MenuItemReadService,
    RestaurantNotFoundError,
)


router = APIRouter(prefix="/cart", tags=["Cart"])


class HeaderCustomerReader:
    def is_active(self, customer_email: str) -> bool:
        return bool(customer_email and "@" in customer_email)


class MenuItemReader:
    def __init__(self):
        self.service = MenuItemReadService(
            MenuItemReadRepository(get_menu_items_path()),
            RestaurantRepository(get_restaurants_path()),
        )

    def get_orderable_item(self, restaurant_id: str, menu_item_id: str):
        try:
            item = self.service.get_menu_item(restaurant_id, menu_item_id)
        except (MenuItemNotFoundError, RestaurantNotFoundError):
            return None
        return item if item.available else None


def _service() -> CartService:
    return CartService(
        CartRepository(get_cart_path()),
        HeaderCustomerReader(),
        MenuItemReader(),
    )


def _customer_email(x_customer_email: str | None) -> str:
    if not x_customer_email:
        raise HTTPException(status_code=401, detail="Authentication required")
    if "@" not in x_customer_email:
        raise HTTPException(status_code=401, detail="Invalid authenticated customer")
    return x_customer_email


@router.get(
    "",
    response_model=CartStored,
    summary="Get the signed-in customer's active cart",
    description="Return the active cart for the authenticated customer.",
    responses={
        401: {"description": "The customer is not authenticated."},
        404: {"description": "The customer has no active cart."},
    },
)
def get_cart(
    x_customer_email: str | None = Header(
        default=None,
        description="Email identifying the authenticated customer.",
    ),
):
    customer_email = _customer_email(x_customer_email)
    cart = _service().get_cart(customer_email)
    if cart is None:
        raise HTTPException(status_code=404, detail="Active cart not found")
    return cart


@router.post(
    "/items",
    response_model=CartStored,
    status_code=201,
    summary="Add a menu item to the active cart",
    description="Add an orderable menu item or increase its quantity for the authenticated customer.",
    responses={
        401: {"description": "The customer is not authenticated."},
        422: {"description": "The quantity or menu item is invalid."},
    },
)
def add_cart_item(
    request: CartAddRequest,
    x_customer_email: str | None = Header(
        default=None,
        description="Email identifying the authenticated customer.",
    ),
):
    customer_email = _customer_email(x_customer_email)
    try:
        return _service().add_item(
            customer_email,
            request.restaurant_id,
            request.menu_item_id,
            request.quantity,
        )
    except CartRuleError as error:
        raise HTTPException(status_code=422, detail=str(error))
