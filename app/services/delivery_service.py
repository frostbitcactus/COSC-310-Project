import uuid
import json
import os

from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol

from app.schemas.delivery import (
    DeliveryStatus,
    DeliveryReading,
    DeliveryWriting,
    DeliveryUpdating,
    DeliveryCustomerInfo
)
from app.schemas.order import Order
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.user_repository import UserRepository
from app.services.order_service import OrderService


class OrderServiceProtocol(Protocol):

    def get_by_id(self, order_id: str) -> Order | None:
        ...

    def transition(self, order_id: str, new_status: str, actor) -> Order:
        ...

    def restore_after_failure(
        self,
        previous: Order,
        expected: Order,
        actor
    ) -> Order:
        ...


class OrderServiceWrapper(OrderServiceProtocol):

    def __init__(self, repository: OrderRepository):
        self.service = OrderService(repository).for_delivery()

    def get_by_id(self, order_id: str) -> Order | None:
        return self.service.get_by_id(order_id)

    def transition(self, order_id: str, new_status: str, actor) -> Order:
        return self.service.transition(order_id, new_status, actor)

    def restore_after_failure(
        self,
        previous: Order,
        expected: Order,
        actor
    ) -> Order:
        return self.service.restore_after_failure(
            previous,
            expected,
            actor
        )


class DeliveryNotFound(Exception):
    pass


class OrderNotFound(Exception):
    pass


class DriverNotFound(Exception):
    pass


class OrderNotReadyForPickup(Exception):
    pass


class DeliveryAlreadyExists(Exception):
    pass


class DriverAlreadyAssigned(Exception):
    pass


class DriverRequired(Exception):
    pass


class InvalidDeliveryStatus(Exception):
    pass


class CustomerNotFound(Exception):
    pass


class DeliveryAddressUnavailable(Exception):
    pass


class RestaurantPermissionDenied(Exception):
    pass


class DeliveryPersistenceFailed(Exception):
    pass


class DeliveryRecoveryFailed(Exception):
    pass


class DeliveryService:

    ACTIVE_DELIVERY_STATUSES = {
        DeliveryStatus.PENDING,
        DeliveryStatus.ASSIGNED,
        DeliveryStatus.PICKED_UP
    }

    def __init__(
        self,
        delivery_repository: DeliveryRepository,
        driver_repository: DriverRepository,
        order_service: OrderServiceProtocol,
        user_repository: UserRepository,
        recovery_path: Path = Path("data/delivery_recovery.jsonl")
    ):
        self.delivery_repository = delivery_repository
        self.driver_repository = driver_repository
        self.order_service = order_service
        self.user_repository = user_repository
        self.recovery_path = Path(recovery_path)

    def _validate_order(self, order: Order | None) -> Order:
        if order is None:
            raise OrderNotFound("Order not found.")

        return order

    def _validate_delivery(
        self,
        delivery: DeliveryReading | None
    ) -> DeliveryReading:
        if delivery is None:
            raise DeliveryNotFound("Delivery not found.")

        return delivery

    def _validate_order_ownership(
        self,
        order: Order,
        current_manager
    ) -> Order:

        if (
            current_manager.role != "admin"
            and (
                current_manager.role != "restaurant_manager"
                or current_manager.restaurant_id is None
                or order.restaurant_id != current_manager.restaurant_id
            )
        ):
            raise RestaurantPermissionDenied(
                "This order does not belong to your restaurant."
            )

        return order

    def _get_delivery_and_order(
        self,
        delivery_id: str,
        current_manager
    ) -> tuple[DeliveryReading, Order]:

        delivery = self._validate_delivery(
            self.delivery_repository.get_by_id(delivery_id)
        )

        order = self._validate_order(
            self.order_service.get_by_id(delivery.order_id)
        )

        self._validate_order_ownership(order, current_manager)

        return delivery, order

    def _update_delivery(
        self,
        delivery_id: str,
        data: DeliveryUpdating
    ) -> DeliveryReading:

        try:
            updated_delivery = self.delivery_repository.update_delivery(
                delivery_id,
                data
            )
        except (OSError, ValueError, TypeError) as error:
            raise DeliveryPersistenceFailed(
                "Delivery could not be saved."
            ) from error

        return self._validate_delivery(updated_delivery)

    def _save_recovery_record(
        self,
        delivery_id: str,
        previous_order: Order,
        updated_order: Order,
        actor,
        error: Exception
    ) -> None:

        record = {
            "delivery_id": delivery_id,
            "order_id": previous_order.order_id,
            "previous_order_status": str(previous_order.order_status),
            "updated_order_status": str(updated_order.order_status),
            "restaurant_id": previous_order.restaurant_id,
            "actor_role": getattr(actor, "role", None),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": str(error)
        }

        self.recovery_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self.recovery_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")
            file.flush()
            os.fsync(file.fileno())

    def _restore_order_after_delivery_failure(
        self,
        delivery_id: str,
        previous_order: Order,
        updated_order: Order,
        actor
    ) -> None:

        try:
            self.order_service.restore_after_failure(
                previous_order,
                updated_order,
                actor
            )

        except Exception as error:

            try:
                self._save_recovery_record(
                    delivery_id,
                    previous_order,
                    updated_order,
                    actor,
                    error
                )

            except Exception as record_error:
                raise DeliveryRecoveryFailed(
                    "Order restoration and recovery-record persistence both "
                    "failed. Manual recovery is required."
                ) from record_error

            raise DeliveryRecoveryFailed(
                "Delivery update failed and order restoration failed. "
                "A recovery record was saved."
            ) from error

    def get_delivery_customer(
        self,
        delivery_id: str,
        current_manager
    ) -> DeliveryCustomerInfo:

        delivery, order = self._get_delivery_and_order(
            delivery_id,
            current_manager
        )

        customer = self.user_repository.get_by_email(order.customer_id)

        if customer is None:
            raise CustomerNotFound("Customer not found.")

        if order.delivery_address is None:
            raise DeliveryAddressUnavailable("Saved delivery address is unavailable for this order.")

        return DeliveryCustomerInfo(
            id=customer.email,
            name=customer.full_name,
            address=order.delivery_address
        )

    def get_all(self, current_manager) -> list[DeliveryReading]:

        deliveries = self.delivery_repository.get_all()
        manager_deliveries = []

        for delivery in deliveries:
            order = self.order_service.get_by_id(delivery.order_id)

            if order is None:
                continue

            if (
                current_manager.role == "admin"
                or order.restaurant_id == current_manager.restaurant_id
            ):
                manager_deliveries.append(delivery)

        return manager_deliveries

    def get_by_id(
        self,
        delivery_id: str,
        current_manager
    ) -> DeliveryReading:

        delivery, order = self._get_delivery_and_order(
            delivery_id,
            current_manager
        )

        return delivery

    def get_by_order_id(
        self,
        order_id: str,
        current_manager
    ) -> DeliveryReading:

        delivery = self._validate_delivery(
            self.delivery_repository.get_by_order_id(order_id)
        )

        order = self._validate_order(
            self.order_service.get_by_id(delivery.order_id)
        )

        self._validate_order_ownership(order, current_manager)

        return delivery

    def create_delivery(
        self,
        order_id: str,
        current_manager
    ) -> DeliveryReading:

        order = self._validate_order(
            self.order_service.get_by_id(order_id)
        )

        self._validate_order_ownership(order, current_manager)

        if order.order_status != "ready_for_pickup":
            raise OrderNotReadyForPickup(
                "Order must be ready for pickup before creating a delivery."
            )

        existing_active_delivery = next(
            (
                delivery
                for delivery in self.get_all(current_manager)
                if delivery.order_id == order_id
                and delivery.status in self.ACTIVE_DELIVERY_STATUSES
            ),
            None
        )

        if existing_active_delivery is not None:
            raise DeliveryAlreadyExists(
                "An active delivery already exists for this order."
            )

        delivery_id = f"delivery-{uuid.uuid4().hex[:15]}"

        data = DeliveryWriting(order_id=order_id)

        return self.delivery_repository.create_delivery(
            delivery_id,
            data
        )

    def assign_driver(
        self,
        delivery_id: str,
        driver_id: str,
        current_manager
    ) -> DeliveryReading:

        delivery, order = self._get_delivery_and_order(
            delivery_id,
            current_manager
        )

        driver = self.driver_repository.get_by_id(driver_id)

        if delivery.status not in {
            DeliveryStatus.PENDING,
            DeliveryStatus.ASSIGNED
        }:
            raise InvalidDeliveryStatus(
                "A driver cannot be assigned to this delivery."
            )

        if driver is None:
            raise DriverNotFound("Driver not found.")

        for existing_delivery in self.delivery_repository.get_all():

            if (
                existing_delivery.driver_id == driver_id
                and existing_delivery.id != delivery_id
                and existing_delivery.status in self.ACTIVE_DELIVERY_STATUSES
            ):
                raise DriverAlreadyAssigned(
                    "This driver already has an active delivery."
                )

        data = DeliveryUpdating(
            driver_id=driver_id,
            status=DeliveryStatus.ASSIGNED
        )

        return self._update_delivery(delivery_id, data)

    def pickup_delivery(
        self,
        delivery_id: str,
        actor,
        current_manager
    ) -> DeliveryReading:

        delivery, order = self._get_delivery_and_order(
            delivery_id,
            current_manager
        )

        if delivery.status != DeliveryStatus.ASSIGNED:
            raise InvalidDeliveryStatus(
                "Only assigned deliveries can be picked up."
            )

        if delivery.driver_id is None:
            raise DriverRequired(
                "A driver must be assigned before pickup."
            )

        updated_order = self._validate_order(
            self.order_service.transition(
                delivery.order_id,
                "out_for_delivery",
                actor
            )
        )

        data = DeliveryUpdating(
            status=DeliveryStatus.PICKED_UP
        )

        try:
            return self._update_delivery(delivery_id, data)

        except Exception:
            self._restore_order_after_delivery_failure(
                delivery_id,
                order,
                updated_order,
                actor
            )
            raise

    def complete_delivery(
        self,
        delivery_id: str,
        actor,
        current_manager
    ) -> DeliveryReading:

        delivery, order = self._get_delivery_and_order(
            delivery_id,
            current_manager
        )

        if delivery.status != DeliveryStatus.PICKED_UP:
            raise InvalidDeliveryStatus(
                "Only picked-up deliveries can be completed."
            )

        updated_order = self._validate_order(
            self.order_service.transition(
                delivery.order_id,
                "delivered",
                actor
            )
        )

        data = DeliveryUpdating(
            status=DeliveryStatus.DELIVERED
        )

        try:
            return self._update_delivery(delivery_id, data)

        except Exception:
            self._restore_order_after_delivery_failure(
                delivery_id,
                order,
                updated_order,
                actor
            )
            raise
