from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException

from app.repositories.order_repository import OrderRepository
from app.schemas.order import Order


def create_order_router(
    repository: OrderRepository,
    get_customer_id: Callable[..., str | None],
) -> APIRouter:
    """Use the shared authentication dependency to identify the signed-in customer."""
    router = APIRouter(prefix="/orders", tags=["Orders"])

    def require_customer_id(customer_id: str | None = Depends(get_customer_id)) -> str:
        if not customer_id:
            raise HTTPException(status_code=401, detail="Sign in to view your orders")
        return customer_id

    @router.get(
        "",
        response_model=list[Order],
        summary="List your orders",
        responses={401: {"description": "Sign-in required"}},
    )
    def list_orders(customer_id: str = Depends(require_customer_id)) -> list[Order]:
        return [
            Order.model_validate(order)
            for order in reversed(repository.load_orders())
            if order["customer_id"] == customer_id
        ]

    @router.get(
        "/{order_id}",
        response_model=Order,
        summary="Get one of your orders",
        responses={
            401: {"description": "Sign-in required"},
            403: {"description": "Order belongs to another customer"},
            404: {"description": "Order not found"},
        },
    )
    def get_order(order_id: str, customer_id: str = Depends(require_customer_id)) -> Order:
        order = repository.get_by_id(order_id)
        if order is None:
            raise HTTPException(status_code=404, detail="Order not found")
        if order["customer_id"] != customer_id:
            raise HTTPException(status_code=403, detail="You can only view your own orders")
        return Order.model_validate(order)

    return router
