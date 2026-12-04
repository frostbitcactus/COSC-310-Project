import uuid
from typing import Protocol
from app.schemas.delivery import DeliveryStatus, DeliveryReading, DeliveryWriting, DeliveryUpdating
from app.schemas.order import Order
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository
from app.repositories.order_repository import OrderRepository

"""
    TODO Once OrderService is implemented, this will act like an adapter.
    Still waiting for P2 implementation.
"""
class OrderServiceProtocol(Protocol):
    def get_by_id(self, order_id: str) -> Order | None:
        ...
    def transition(self, order_id: str,new_status: str, actor) -> Order | None: 
        ...

class OrderServiceWrapper(OrderServiceProtocol):
    def __init__(self, repository: OrderRepository):
        self.repository = repository

    def get_by_id(self, order_id: str) -> Order | None:
        order = self.repository.get_by_id(order_id)

        if order is None:
            return None

        return Order(**order)

    def transition(self, order_id: str, new_status: str, actor) -> Order | None:
        order = self.get_by_id(order_id)

        if order is None:
            return None
        # Temporary placeholder until real OrderService exists
        return order.model_copy(update={"order_status": new_status})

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

class DeliveryService:
    ACTIVE_DELIVERY_STATUSES = {DeliveryStatus.PENDING, DeliveryStatus.ASSIGNED, DeliveryStatus.PICKED_UP}

    def __init__(self, delivery_repository: DeliveryRepository, driver_repository: DriverRepository, order_service : OrderServiceProtocol):
        self.delivery_repository = delivery_repository
        self.driver_repository = driver_repository
        self.order_service = order_service

    def _validate_order(self, order: Order | None) -> Order:
        if order is None:
            raise OrderNotFound("Order not found.")

        return order

    def _validate_delivery(self, delivery: DeliveryReading | None) -> DeliveryReading:
        if delivery is None:
            raise DeliveryNotFound("Delivery not found.")

        return delivery

    def _update_delivery(self, delivery_id: str, data: DeliveryUpdating) -> DeliveryReading:
        updated_delivery = self.delivery_repository.update_delivery(delivery_id, data)
        return self._validate_delivery(updated_delivery)

    def get_all(self) -> list[DeliveryReading]:
        return self.delivery_repository.get_all()

    def get_by_id(self, delivery_id: str) -> DeliveryReading:
        delivery : DeliveryReading | None = self.delivery_repository.get_by_id(delivery_id)
        return self._validate_delivery(delivery)

    def get_by_order_id(self, order_id: str) -> DeliveryReading:
        delivery : DeliveryReading | None = self.delivery_repository.get_by_order_id(order_id)
        return self._validate_delivery(delivery)

    def create_delivery(self, order_id: str) -> DeliveryReading:
        order =  self._validate_order(self.order_service.get_by_id(order_id))
    
        if order.order_status != "ready_for_pickup":
            raise OrderNotReadyForPickup("Order must be ready for pickup before creating a delivery.")

        existing_active_delivery = next((delivery for delivery in self.get_all() if delivery.order_id == order_id and delivery.status in self.ACTIVE_DELIVERY_STATUSES), None)

        if existing_active_delivery is not None:
            raise DeliveryAlreadyExists("An active delivery already exists for this order.")

        delivery_id : str = f"delivery-{uuid.uuid4().hex[:15]}"
        data : DeliveryWriting = DeliveryWriting(order_id = order_id)

        return self.delivery_repository.create_delivery(delivery_id, data)

    def assign_driver(self, delivery_id: str, driver_id: str) -> DeliveryReading:
        delivery : DeliveryReading = self.get_by_id(delivery_id)
        driver = self.driver_repository.get_by_id(driver_id)

        if delivery.status not in {DeliveryStatus.PENDING, DeliveryStatus.ASSIGNED}:
            raise InvalidDeliveryStatus("A driver cannot be assigned to this delivery.")

        if driver is None:
            raise DriverNotFound("Driver not found.")

        for existing_delivery in self.get_all():
            if existing_delivery.driver_id == driver_id and existing_delivery.id != delivery_id and existing_delivery.status in self.ACTIVE_DELIVERY_STATUSES:
                raise DriverAlreadyAssigned("This driver already has an active delivery.")

        data : DeliveryUpdating = DeliveryUpdating(driver_id = driver_id, status=DeliveryStatus.ASSIGNED)

        return self._update_delivery(delivery_id, data)

    def pickup_delivery(self, delivery_id: str, actor) -> DeliveryReading:
        delivery : DeliveryReading = self.get_by_id(delivery_id)

        if delivery.status != DeliveryStatus.ASSIGNED:
            raise InvalidDeliveryStatus("Only assigned deliveries can be picked up.")

        if delivery.driver_id is None:
            raise DriverRequired("A driver must be assigned before pickup.")

        self._validate_order(self.order_service.transition(delivery.order_id,"out_for_delivery", actor))

        data : DeliveryUpdating = DeliveryUpdating(status = DeliveryStatus.PICKED_UP)
        return self._update_delivery(delivery_id, data)

    def complete_delivery(self, delivery_id: str, actor) -> DeliveryReading:
        delivery : DeliveryReading = self.get_by_id(delivery_id)

        if delivery.status != DeliveryStatus.PICKED_UP:
            raise InvalidDeliveryStatus("Only picked-up deliveries can be completed.")

        self._validate_order(self.order_service.transition(delivery.order_id, "delivered", actor))

        data : DeliveryUpdating = DeliveryUpdating(status = DeliveryStatus.DELIVERED)
        return self._update_delivery(delivery_id, data)
