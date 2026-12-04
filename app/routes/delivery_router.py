from fastapi import APIRouter, Depends, HTTPException, status, Path
from typing import NoReturn

from app.schemas.order import Order
from app.schemas.delivery import DeliveryReading
from app.schemas.users import UserReading

from app.repositories.order_repository import OrderRepository
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository

from app.services.delivery_service import OrderServiceWrapper, DeliveryService
from app.services.delivery_service import (
    DeliveryNotFound, OrderNotFound, OrderNotReadyForPickup, DeliveryAlreadyExists, DriverNotFound,
    InvalidDeliveryStatus, DriverAlreadyAssigned, DriverRequired
)
from app.routes.auth_router import get_current_restaurant_manager, get_current_user
from app.core.config import get_delivery_path, get_driver_path, get_orders_path

router = APIRouter(tags=["Deliveries"])

"""
    TODO CHANGE FakeOrderService into OrderService once P2 implemented OrderService
"""
def _deliver_service() -> DeliveryService:
    return DeliveryService(DeliveryRepository(get_delivery_path()), DriverRepository(get_driver_path()), OrderServiceWrapper(OrderRepository(get_orders_path())))

def _handle_not_found(error: Exception) -> NoReturn:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))

def _ensure_delivery_access(current_user: UserReading, order: Order) -> None:
    if current_user.role in ("restaurant_manager", "admin"):
        return

    if (current_user.role == "customer" and current_user.email == order.customer_id):
        return

    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="You do not have access to this delivery",)

@router.get(
    "/deliveries", response_model=list[DeliveryReading],
    summary="List all deliveries",
    description="Returns all deliveries."
)

def get_deliveries(current_manager : UserReading = Depends(get_current_restaurant_manager)) -> list[DeliveryReading]:
    print("Delivery Path:", get_delivery_path())
    deliveries = _deliver_service().get_all()
    print("Deliveries:", deliveries)
    return _deliver_service().get_all()

@router.get(
    "/deliveries/{delivery_id}", response_model=DeliveryReading,
    summary="Get a delivery",
    description="Returns a delivery.",
)
def get_delivery(delivery_id: str = Path(..., description="Unique ID of the delivery to retrieve."), current_user: UserReading = Depends(get_current_user)) -> DeliveryReading:
    service : DeliveryService = _deliver_service()

    try:
        delivery = service.get_by_id(delivery_id)

        order = service._validate_order(service.order_service.get_by_id(delivery.order_id))

        _ensure_delivery_access(current_user, order)

        return delivery

    except (DeliveryNotFound, OrderNotFound) as error:
        _handle_not_found(error)

@router.get(
    "/orders/{order_id}/delivery", response_model=DeliveryReading,
    summary="Get delivery by order ID",
    description="Returns the delivery associated with an order.",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Order or Delivery Not Found"}
    }
)
def get_delivery_by_order_id(order_id: str = Path(..., description="Unique ID of the order."), current_user: UserReading = Depends(get_current_user)) -> DeliveryReading:
    service : DeliveryService = _deliver_service()

    try:
        order = service._validate_order(service.order_service.get_by_id(order_id))
        _ensure_delivery_access(current_user, order)
        return service.get_by_order_id(order_id)

    except OrderNotFound as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))

    except DeliveryNotFound as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))

@router.post(
    "/orders/{order_id}/delivery",
    response_model=DeliveryReading,
    status_code=status.HTTP_201_CREATED,
    summary="Create a delivery",
    description="Creates a delivery for an order that is ready for pickup.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication Required"},
        status.HTTP_403_FORBIDDEN: {"description": "Restaurant Manager Required"},
        status.HTTP_404_NOT_FOUND: {"description": "Order Not Found"},
        status.HTTP_409_CONFLICT: {"description": "Order Not Ready or Delivery Already Exists"}
    }
)
def create_delivery(order_id: str = Path(..., description="Unique ID of the order."), current_manager: UserReading = Depends(get_current_restaurant_manager)) -> DeliveryReading:
    try:
        return _deliver_service().create_delivery(order_id)

    except OrderNotFound as error:
        _handle_not_found(error)

    except (OrderNotReadyForPickup, DeliveryAlreadyExists) as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))

@router.patch(
    "/deliveries/{delivery_id}/assign/{driver_id}",
    response_model=DeliveryReading,
    summary="Assign a driver",
    description="Assigns a driver to a delivery.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication Required"},
        status.HTTP_403_FORBIDDEN: {"description": "Restaurant Manager Required"},
        status.HTTP_404_NOT_FOUND: {"description": "Delivery or Driver Not Found"},
        status.HTTP_409_CONFLICT: {"description": "Driver Already Assigned or Invalid Delivery Status"}
    }
)
def assign_driver(delivery_id: str = Path(..., description="Unique ID of the delivery to retrieve."), driver_id: str = Path(..., description="Unique ID of the driver to assign."), current_manager: UserReading = Depends(get_current_restaurant_manager)) -> DeliveryReading:
    try:
        return _deliver_service().assign_driver(delivery_id, driver_id)

    except (DeliveryNotFound, DriverNotFound) as error:
        _handle_not_found(error)

    except (DriverAlreadyAssigned, InvalidDeliveryStatus) as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))

@router.patch(
    "/deliveries/{delivery_id}/pickup",
    response_model=DeliveryReading,
    summary="Pick up a delivery",
    description="Marks an assigned delivery as picked up.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication Required"},
        status.HTTP_403_FORBIDDEN: {"description": "Restaurant Manager Required"},
        status.HTTP_404_NOT_FOUND: {"description": "Delivery or Order Not Found"},
        status.HTTP_409_CONFLICT: {"description": "Invalid Delivery Status or Driver Required"}
    }
)
def pickup_delivery(delivery_id: str = Path(..., description="Unique ID of the delivery to retrieve."), current_manager: UserReading = Depends(get_current_restaurant_manager)) -> DeliveryReading:
    try:
        return _deliver_service().pickup_delivery(delivery_id, current_manager)

    except (DeliveryNotFound, OrderNotFound) as error:
        _handle_not_found(error)

    except (InvalidDeliveryStatus, DriverRequired) as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))

@router.patch(
    "/deliveries/{delivery_id}/complete",
    response_model=DeliveryReading,
    summary="Complete a delivery",
    description="Marks a picked-up delivery as delivered.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication Required"},
        status.HTTP_403_FORBIDDEN: {"description": "Restaurant Manager Required"},
        status.HTTP_404_NOT_FOUND: {"description": "Delivery or Order Not Found"},
        status.HTTP_409_CONFLICT: {"description": "Invalid Delivery Status"}
    }
)
def complete_delivery(delivery_id: str = Path(..., description="Unique ID of the delivery to retrieve."), current_manager: UserReading = Depends(get_current_restaurant_manager)) -> DeliveryReading:
    try:
        return _deliver_service().complete_delivery(delivery_id, current_manager)

    except (DeliveryNotFound, OrderNotFound) as error:
        _handle_not_found(error)

    except InvalidDeliveryStatus as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))