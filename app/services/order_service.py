"""Ownership, retrieval and lifecycle policy; independent of HTTP."""
from datetime import datetime, timezone

from app.repositories.order_repository import OrderRepository
from app.schemas.order import Order
from app.schemas.users import UserReading
from app.services.order_status import can_transition


class OrderNotFound(Exception):
    pass


class OrderPermissionDenied(Exception):
    pass


class InvalidOrderTransition(Exception):
    pass


class OrderPersistenceFailed(Exception):
    pass


class OrderService:
    def __init__(self, repository: OrderRepository, restaurant_repository=None):
        self.repository = repository
        self.restaurant_repository = restaurant_repository

    @staticmethod
    def _active(actor: UserReading):
        if actor is None or not actor.active:
            raise OrderPermissionDenied("An active account is required")

    @classmethod
    def _manager(cls, actor: UserReading, restaurant_id: str):
        cls._active(actor)
        if actor.role == "admin":
            return
        if actor.role != "restaurant_manager" or actor.restaurant_id != restaurant_id:
            raise OrderPermissionDenied("You can only manage your own restaurant's orders")

    def get_by_id(self, order_id: str) -> Order | None:
        """Internal lookup for services. HTTP callers must use get_for_actor()."""
        record = self.repository.get_by_id(order_id)
        return Order.model_validate(record) if record is not None else None

    def _require_order(self, order_id: str) -> Order:
        order = self.get_by_id(order_id)
        if order is None:
            raise OrderNotFound("Order not found")
        return order

    def get_for_actor(self, order_id: str, actor: UserReading) -> Order:
        self._active(actor)
        order = self._require_order(order_id)
        if actor.role == "customer":
            if order.customer_id != str(actor.email).lower():
                raise OrderPermissionDenied("You can only view your own orders")
        else:
            self._manager(actor, order.restaurant_id)
        return order

    def list_for_customer(self, actor: UserReading) -> list[Order]:
        self._active(actor)
        if actor.role != "customer":
            raise OrderPermissionDenied("Customer role required")
        return [Order.model_validate(record) for record in reversed(self.repository.load_orders())
                if record["customer_id"] == str(actor.email).lower()]

    def list_for_restaurant(self, restaurant_id: str, actor: UserReading) -> list[Order]:
        self._manager(actor, restaurant_id)
        if self.restaurant_repository is not None and self.restaurant_repository.get_by_id(restaurant_id) is None:
            raise OrderNotFound("Restaurant not found")
        return [Order.model_validate(record) for record in reversed(self.repository.load_orders())
                if record["restaurant_id"] == restaurant_id]

    def list_all(self, actor: UserReading) -> list[Order]:
        self._active(actor)
        if actor.role != "admin":
            raise OrderPermissionDenied("Admin role required")
        return [Order.model_validate(record) for record in reversed(self.repository.load_orders())]

    def _transition(self, order_id: str, new_status: str, actor: UserReading, *, delivery=False) -> Order:
        self._active(actor)
        with self.repository.transaction():
            order = self._require_order(order_id)
            if actor.role == "customer":
                if order.customer_id != str(actor.email).lower() or new_status != "cancelled":
                    raise OrderPermissionDenied("Customers may only cancel their own orders")
            else:
                self._manager(actor, order.restaurant_id)
            if not can_transition(order.order_status, new_status, actor, delivery=delivery):
                raise InvalidOrderTransition(f"Cannot move order from {order.order_status} to {new_status}")
            record = order.model_dump()
            record.update(order_status=new_status, status_updated_at=datetime.now(timezone.utc))
            updated = Order.model_validate(record)
            try:
                saved = self.repository.replace_order(updated)
            except (OSError, ValueError, TypeError) as error:
                raise OrderPersistenceFailed("Order status could not be saved") from error
            if saved is None:
                raise OrderNotFound("Order not found")
            return Order.model_validate(saved)

    def transition(self, order_id: str, new_status: str, actor: UserReading) -> Order:
        """Public manager/admin transitions. Delivery steps are forbidden here."""
        return self._transition(order_id, new_status, actor)

    def cancel(self, order_id: str, actor: UserReading) -> Order:
        return self.transition(order_id, "cancelled", actor)

    def for_delivery(self):
        """Supply this adapter to DeliveryService; never accept a delivery flag from HTTP."""
        return DeliveryOrderService(self)


class DeliveryOrderService:
    def __init__(self, service: OrderService):
        self.service = service

    def get_by_id(self, order_id: str) -> Order | None:
        return self.service.get_by_id(order_id)

    def transition(self, order_id: str, new_status: str, actor: UserReading) -> Order:
        return self.service._transition(order_id, new_status, actor, delivery=True)

    def restore_after_failure(self, previous: Order, expected: Order, actor: UserReading) -> Order:
        """Compensate only our unchanged last delivery transition, under the same lock.

        This is not a transaction across the order and delivery files. The caller
        must handle a second failure and persist a recovery record if needed.
        """
        self.service._manager(actor, previous.restaurant_id)
        if previous.order_id != expected.order_id or not can_transition(
            previous.order_status, expected.order_status, actor, delivery=True
        ):
            raise InvalidOrderTransition("Not a compensatable delivery transition")
        with self.service.repository.transaction():
            current = self.service._require_order(previous.order_id)
            if current != expected:
                raise InvalidOrderTransition("Order changed after the delivery transition")
            # Do not let compensation modify purchased fields supplied by a caller.
            if current.model_dump(exclude={"order_status", "status_updated_at"}) != previous.model_dump(
                exclude={"order_status", "status_updated_at"}
            ):
                raise InvalidOrderTransition("Compensation must preserve the purchase snapshot")
            try:
                self.service.repository.replace_order(previous)
            except (OSError, ValueError, TypeError) as error:
                raise OrderPersistenceFailed("Order recovery could not be saved") from error
            return previous
