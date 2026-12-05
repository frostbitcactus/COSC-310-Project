
from fastapi import APIRouter, Depends, HTTPException, status, Path
from typing import NoReturn

from app.schemas.order import Order
from app.schemas.delivery import DeliveryReading, DeliveryCustomerInfo
from app.schemas.users import UserReading

from app.repositories.order_repository import OrderRepository
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository
from app.repositories.user_repository import UserRepository

from app.services.delivery_service import (
    OrderServiceWrapper,
    DeliveryService,
    DeliveryNotFound,
    OrderNotFound,
    OrderNotReadyForPickup,
    DeliveryAlreadyExists,
    DriverNotFound,
    InvalidDeliveryStatus,
    DriverAlreadyAssigned,
    DriverRequired,
    CustomerNotFound,
    DeliveryAddressUnavailable,
    RestaurantPermissionDenied,
    DeliveryPersistenceFailed,
    DeliveryRecoveryFailed
)
from app.services.order_service import InvalidOrderTransition, OrderPersistenceFailed

from app.routes.auth_router import (
    get_current_user,
    require_roles
)

from app.core.config import (
    get_delivery_path,
    get_driver_path,
    get_orders_path,
    get_users_path
)

router = APIRouter(tags=["Deliveries"])

get_restaurant_staff = require_roles("restaurant_manager", "admin")


def _deliver_service() -> DeliveryService:
    return DeliveryService(
        DeliveryRepository(get_delivery_path()),
        DriverRepository(get_driver_path()),
        OrderServiceWrapper(OrderRepository(get_orders_path())),
        UserRepository(get_users_path())
    )


def _handle_not_found(error: Exception) -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=str(error)
    )


def _handle_save_failure(error: Exception) -> NoReturn:
    if isinstance(error, InvalidOrderTransition):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=str(error)
    )


def _ensure_delivery_access(
    current_user: UserReading,
    order: Order
) -> None:

    if current_user.role == "admin":
        return

    if current_user.role == "restaurant_manager":
        if (
            current_user.restaurant_id is not None
            and current_user.restaurant_id == order.restaurant_id
        ):
            return

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This order does not belong to your restaurant."
        )

    if (
        current_user.role == "customer"
        and str(current_user.email).lower() == str(order.customer_id).lower()
    ):
        return

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have access to this delivery."
    )


@router.get(
    "/deliveries/{delivery_id}/customer",
    response_model=DeliveryCustomerInfo,
    summary="Get delivery customer",
    description="Retrieves the name and address of the customer associated with a delivery. Only the restaurant manager assigned to the delivery's restaurant or an admin can access this information."
)
def get_delivery_customer(
    delivery_id: str = Path(
        ...,
        description="Unique ID of the delivery whose customer information is being retrieved."
    ),
    current_manager: UserReading = Depends(get_restaurant_staff)
) -> DeliveryCustomerInfo:

    service = _deliver_service()

    try:
        return service.get_delivery_customer(
            delivery_id,
            current_manager
        )

    except (DeliveryNotFound, OrderNotFound, CustomerNotFound) as error:
        _handle_not_found(error)

    except DeliveryAddressUnavailable as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))

    except RestaurantPermissionDenied as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )


@router.get(
    "/deliveries",
    response_model=list[DeliveryReading],
    summary="List all deliveries",
    description="Returns deliveries belonging to the current manager's restaurant, or every delivery for an admin."
)
def get_deliveries(
    current_manager: UserReading = Depends(get_restaurant_staff)
) -> list[DeliveryReading]:

    return _deliver_service().get_all(current_manager)


@router.get(
    "/deliveries/{delivery_id}",
    response_model=DeliveryReading,
    summary="Get a delivery",
    description="Returns a delivery if the current user has access."
)
def get_delivery(
    delivery_id: str = Path(
        ...,
        description="Unique ID of the delivery to retrieve."
    ),
    current_user: UserReading = Depends(get_current_user)
) -> DeliveryReading:

    service = _deliver_service()

    try:
        if current_user.role == "restaurant_manager":
            return service.get_by_id(delivery_id, current_user)

        delivery = service._validate_delivery(
            service.delivery_repository.get_by_id(delivery_id)
        )

        order = service._validate_order(
            service.order_service.get_by_id(delivery.order_id)
        )

        _ensure_delivery_access(current_user, order)

        return delivery

    except (DeliveryNotFound, OrderNotFound) as error:
        _handle_not_found(error)

    except RestaurantPermissionDenied as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )


@router.get(
    "/orders/{order_id}/delivery",
    response_model=DeliveryReading,
    summary="Get delivery by order ID",
    description="Returns the delivery associated with an order."
)
def get_delivery_by_order_id(
    order_id: str = Path(
        ...,
        description="Unique ID of the order."
    ),
    current_user: UserReading = Depends(get_current_user)
) -> DeliveryReading:

    service = _deliver_service()

    try:
        order = service._validate_order(
            service.order_service.get_by_id(order_id)
        )

        _ensure_delivery_access(current_user, order)

        if current_user.role == "restaurant_manager":
            return service.get_by_order_id(order_id, current_user)

        return service._validate_delivery(
            service.delivery_repository.get_by_order_id(order_id)
        )

    except (OrderNotFound, DeliveryNotFound) as error:
        _handle_not_found(error)

    except RestaurantPermissionDenied as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )


@router.post(
    "/orders/{order_id}/delivery",
    response_model=DeliveryReading,
    status_code=status.HTTP_201_CREATED,
    summary="Create a delivery",
    description="Creates a delivery for an order that is ready for pickup.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication Required"},
        status.HTTP_403_FORBIDDEN: {"description": "Restaurant Permission Denied"},
        status.HTTP_404_NOT_FOUND: {"description": "Order Not Found"},
        status.HTTP_409_CONFLICT: {"description": "Order Not Ready or Delivery Already Exists"}
    }
)
def create_delivery(
    order_id: str = Path(
        ...,
        description="Unique ID of the order."
    ),
    current_manager: UserReading = Depends(get_restaurant_staff)
) -> DeliveryReading:

    try:
        return _deliver_service().create_delivery(
            order_id,
            current_manager
        )

    except OrderNotFound as error:
        _handle_not_found(error)

    except RestaurantPermissionDenied as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )

    except (OrderNotReadyForPickup, DeliveryAlreadyExists) as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )


@router.patch(
    "/deliveries/{delivery_id}/assign/{driver_id}",
    response_model=DeliveryReading,
    summary="Assign a driver",
    description="Assigns a driver to a delivery."
)
def assign_driver(
    delivery_id: str = Path(
        ...,
        description="Unique ID of the delivery."
    ),
    driver_id: str = Path(
        ...,
        description="Unique ID of the driver."
    ),
    current_manager: UserReading = Depends(get_restaurant_staff)
) -> DeliveryReading:

    try:
        return _deliver_service().assign_driver(
            delivery_id,
            driver_id,
            current_manager
        )

    except (DeliveryNotFound, DriverNotFound, OrderNotFound) as error:
        _handle_not_found(error)

    except RestaurantPermissionDenied as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )

    except (DriverAlreadyAssigned, InvalidDeliveryStatus) as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )


@router.patch(
    "/deliveries/{delivery_id}/pickup",
    response_model=DeliveryReading,
    summary="Pick up a delivery",
    description="Marks an assigned delivery as picked up."
)
def pickup_delivery(
    delivery_id: str = Path(
        ...,
        description="Unique ID of the delivery."
    ),
    current_manager: UserReading = Depends(get_restaurant_staff)
) -> DeliveryReading:

    try:
        return _deliver_service().pickup_delivery(
            delivery_id,
            current_manager,
            current_manager
        )

    except (DeliveryNotFound, OrderNotFound) as error:
        _handle_not_found(error)

    except RestaurantPermissionDenied as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )

    except (InvalidDeliveryStatus, DriverRequired) as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )

    except (
        InvalidOrderTransition,
        OrderPersistenceFailed,
        DeliveryPersistenceFailed,
        DeliveryRecoveryFailed
    ) as error:
        _handle_save_failure(error)


@router.patch(
    "/deliveries/{delivery_id}/complete",
    response_model=DeliveryReading,
    summary="Complete a delivery",
    description="Marks a picked-up delivery as delivered."
)
def complete_delivery(
    delivery_id: str = Path(
        ...,
        description="Unique ID of the delivery."
    ),
    current_manager: UserReading = Depends(get_restaurant_staff)
) -> DeliveryReading:

    try:
        return _deliver_service().complete_delivery(
            delivery_id,
            current_manager,
            current_manager
        )

    except (DeliveryNotFound, OrderNotFound) as error:
        _handle_not_found(error)

    except RestaurantPermissionDenied as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )

    except InvalidDeliveryStatus as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )

    except (
        InvalidOrderTransition,
        OrderPersistenceFailed,
        DeliveryPersistenceFailed,
        DeliveryRecoveryFailed
    ) as error:
        _handle_save_failure(error)
