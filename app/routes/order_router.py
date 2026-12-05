from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel, ConfigDict

from app.core.config import get_menu_items_path, get_orders_path, get_restaurants_path, get_carts_path
from app.repositories.cart_repository import CartRepository
from app.repositories.menu_item_repository import MenuItemRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.routes.auth_router import get_active_customer, get_current_user
from app.schemas.order import Order
from app.schemas.order_item import OrderItem
from app.schemas.users import UserReading
from app.services.checkout_service import CartCloseFailed, CheckoutService, InvalidCheckout, OrderSaveFailed
from app.services.menu_item_service import (
    MenuItemNotFoundError, MenuItemService, MenuItemUnavailableError, RestaurantNotFoundError,
)

from app.services.order_service import (
    OrderService, OrderNotFound, OrderPermissionDenied, InvalidOrderTransition, OrderPersistenceFailed,
)
from app.services.order_status import OrderStatus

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


class OrderStatusRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    order_status: OrderStatus


ORDER_ERRORS = {
    401: {"description": "Sign-in required or account inactive"},
    403: {"description": "Wrong role or order/restaurant ownership"},
    404: {"description": "Order or restaurant not found"},
    409: {"description": "Invalid transition, cancellation window or terminal order"},
    503: {"description": "Order update could not be persisted"},
}


def get_order_service() -> OrderService:
    return OrderService(get_order_repository(), RestaurantRepository(get_restaurants_path()))


def _order_call(operation):
    try:
        return operation()
    except OrderNotFound as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except OrderPermissionDenied as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    except InvalidOrderTransition as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except OrderPersistenceFailed as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@router.get(
    "/orders", response_model=list[Order], summary="List your saved orders",
    description="Return only the signed-in customer's saved purchase snapshots, newest saved record first.",
    responses={401: ORDER_ERRORS[401], 403: ORDER_ERRORS[403]},
)
def list_orders(customer: UserReading = Depends(get_active_customer)):
    return _order_call(lambda: get_order_service().list_for_customer(customer))


@router.get(
    "/orders/{order_id}", response_model=Order, summary="View a saved order",
    description="Customers see their own orders, managers their restaurant's orders, and admins all orders.",
    responses=ORDER_ERRORS,
)
def get_order(order_id: str = Path(description="Saved order ID"), user: UserReading = Depends(get_current_user)):
    return _order_call(lambda: get_order_service().get_for_actor(order_id, user))


@router.patch(
    "/orders/{order_id}/status", response_model=Order, summary="Advance an order's status",
    description="Own restaurant managers and admins may accept, prepare and mark ready. "
                "Only delivery service integration may mark out_for_delivery or delivered. "
                "Cancellation uses POST /orders/{order_id}/cancel.",
    responses=ORDER_ERRORS,
)
def update_order_status(data: OrderStatusRequest, order_id: str = Path(description="Saved order ID"), user: UserReading = Depends(get_current_user)):
    def update():
        if user.role not in {"restaurant_manager", "admin"}:
            raise OrderPermissionDenied("Manager or admin role required")
        if data.order_status == "cancelled":
            raise InvalidOrderTransition("Use the cancellation endpoint")
        return get_order_service().transition(order_id, data.order_status, user)
    return _order_call(update)


@router.post(
    "/orders/{order_id}/cancel", response_model=Order, summary="Cancel an eligible order",
    description="An owning customer may cancel a placed order. Own managers/admins may cancel "
                "placed or accepted orders. Terminal orders cannot be cancelled or changed.",
    responses=ORDER_ERRORS,
)
def cancel_order(order_id: str = Path(description="Saved order ID"), user: UserReading = Depends(get_current_user)):
    return _order_call(lambda: get_order_service().cancel(order_id, user))


@router.get(
    "/restaurants/{restaurant_id}/orders", response_model=list[Order], summary="List restaurant orders",
    description="Return the own restaurant manager's queue, or an admin's selected restaurant queue.",
    responses=ORDER_ERRORS,
)
def restaurant_orders(restaurant_id: str = Path(description="Restaurant ID whose order queue is requested"), user: UserReading = Depends(get_current_user)):
    return _order_call(lambda: get_order_service().list_for_restaurant(restaurant_id, user))


@router.get(
    "/admin/orders", response_model=list[Order], summary="List all orders (admin)",
    description="Admin-only view of saved orders, newest saved record first.", responses=ORDER_ERRORS,
)
def all_orders(user: UserReading = Depends(get_current_user)):
    return _order_call(lambda: get_order_service().list_all(user))
