from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel

from app.core.config import get_menu_items_path, get_orders_path, get_restaurants_path, get_carts_path
from app.repositories.cart_repository import CartRepository
from app.repositories.menu_item_repository import MenuItemRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.routes.auth_router import get_active_customer
from app.schemas.order import Order
from app.schemas.order_item import OrderItem
from app.schemas.users import UserReading
from app.services.checkout_service import CartCloseFailed, CheckoutService, InvalidCheckout, OrderSaveFailed
from app.services.menu_item_service import (
    MenuItemNotFoundError, MenuItemService, MenuItemUnavailableError, RestaurantNotFoundError,
)

router = APIRouter(tags=["Orders"])


class CheckoutRequest(BaseModel):
    """Checkout derives its inputs from the authenticated customer and stored cart."""
    pass


class CheckoutPreview(BaseModel):
    cart_id: str
    customer_id: str
    restaurant_id: str
    restaurant_name: str
    delivery_address: str
    items: list[OrderItem]
    subtotal: float
    tax: float
    delivery_fee: float
    total_price: float


def get_order_repository() -> OrderRepository:
    return OrderRepository(get_orders_path())


def get_checkout_service() -> CheckoutService:
    restaurant_repository = RestaurantRepository(get_restaurants_path())
    return CheckoutService(
        CartRepository(get_carts_path()),
        get_order_repository(),
        restaurant_repository,
        MenuItemService(MenuItemRepository(get_menu_items_path()), restaurant_repository),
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
        503: {"description": "Order save or cart close failed; retrying after a cart-close failure returns the saved order"},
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


@router.get(
    "/orders", response_model=list[Order], summary="List your saved orders",
    description="Return only the signed-in customer's saved orders, newest saved record first.",
    responses={401: {"description": "Sign-in required"}},
)
def list_orders(customer: UserReading = Depends(get_active_customer)):
    return [
        Order.model_validate(record)
        for record in reversed(get_order_repository().load_orders())
        if record["customer_id"] == str(customer.email).lower()
    ]


@router.get(
    "/orders/{order_id}", response_model=Order, summary="View one of your saved orders",
    description="Return the saved purchase snapshot, checking that it belongs to the signed-in customer.",
    responses={403: {"description": "Order belongs to another customer"}, 404: {"description": "Order not found"}},
)
def get_order(order_id: str = Path(description="ID of the saved order"), customer: UserReading = Depends(get_active_customer)):
    record = get_order_repository().get_by_id(order_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Order not found")
    if record["customer_id"] != str(customer.email).lower():
        raise HTTPException(status_code=403, detail="You can only view your own orders")
    return Order.model_validate(record)
