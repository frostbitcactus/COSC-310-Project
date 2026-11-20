from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel

from app.core.config import get_menu_items_path, get_orders_path, get_restaurants_path, get_carts_path
from app.repositories.cart_repository import CartRepository
from app.repositories.menu_item_read_repository import MenuItemReadRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.routes.auth_router import get_active_customer
from app.schemas.order import Order
from app.schemas.order_item import OrderItem
from app.schemas.users import UserReading
from app.services.checkout_service import CartCloseFailed, CheckoutService, InvalidCheckout, OrderSaveFailed
from app.services.menu_item_read_service import (
    MenuItemNotFoundError, MenuItemReadService, MenuItemUnavailableError, RestaurantNotFoundError,
)

router = APIRouter(tags=["Orders"])


class CheckoutRequest(BaseModel):
    """Checkout derives its inputs from the authenticated customer and stored cart."""
    pass


class CheckoutPreview(BaseModel):
    cart_id: str
    customer_id: str
    restaurant_id: str
    items: list[OrderItem]
    subtotal: Decimal
    total_price: Decimal


def get_order_repository() -> OrderRepository:
    return OrderRepository(get_orders_path())


def get_checkout_service() -> CheckoutService:
    restaurant_repository = RestaurantRepository(get_restaurants_path())
    return CheckoutService(
        CartRepository(get_carts_path()),
        get_order_repository(),
        restaurant_repository,
        MenuItemReadService(MenuItemReadRepository(get_menu_items_path()), restaurant_repository),
    )


@router.get(
    "/checkout", response_model=CheckoutPreview, summary="Preview checkout using current prices",
    description="Read the signed-in customer's cart and check its current menu prices, availability and delivery minimum.",
    responses={400: {"description": "Cart cannot be checked out"}, 401: {"description": "Sign-in required"},
               404: {"description": "Restaurant or menu item not found"}},
)
def preview_checkout(customer: UserReading = Depends(get_active_customer)):
    try:
        return get_checkout_service().preview(customer)
    except (InvalidCheckout, MenuItemUnavailableError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except (RestaurantNotFoundError, MenuItemNotFoundError) as error:
        raise HTTPException(status_code=404, detail="Restaurant or menu item not found") from error


@router.post(
    "/checkout", response_model=Order, status_code=201,
    summary="Save an order from your active cart",
    description="Recheck current menu prices and availability, save the order, then close the cart. "
                "The total includes the shared cart tax and delivery fee. Prices supplied by the client are ignored.",
    responses={
        400: {"description": "Cart cannot be checked out"},
        401: {"description": "Sign-in required or account inactive"},
        403: {"description": "Customer role required"},
        404: {"description": "Restaurant or menu item not found"},
        503: {"description": "Order save or cart close failed"},
    },
)
def checkout(data: CheckoutRequest | None = None, customer: UserReading = Depends(get_active_customer)):
    try:
        return get_checkout_service().create_order(customer)
    except (InvalidCheckout, MenuItemUnavailableError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except (RestaurantNotFoundError, MenuItemNotFoundError) as error:
        raise HTTPException(status_code=404, detail="Restaurant or menu item not found") from error
    except OrderSaveFailed as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except CartCloseFailed as error:
        raise HTTPException(status_code=503, detail={
            "message": str(error), "order_id": error.order_id,
        }) from error


