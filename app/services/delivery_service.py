import uuid
from app.schemas.delivery import DeliveryStatus, DeliveryReading, DeliveryWriting, DeliveryUpdating
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository

"""
    DELETE FakeOrderService. THIS IS ONLY IMPLEMENTED AS A PLACEHOLDER FOR DeliveryService.
    Still waiting for P2 implementation.
"""
from app.schemas.order import Order

class FakeOrderService:
    def __init__(self):
        self.orders: dict[str, Order] = {}

    def add_order(self, order: Order) -> None:
        self.orders[order.order_id] = order

    def get_by_id(self, order_id: str,) -> Order | None:
        return self.orders.get(order_id)

    def transition(self, order_id: str, status: str,) -> Order | None:
        order = self.orders.get(order_id)

        if order is None:
            return None
        
        updated_order = order.model_copy(update={"order_status": status,})

        self.orders[order_id] = updated_order

        return updated_order

"""
    CHANGE type hints of order_service in the constructor of Delivery once the real OrderService is implemented
    Still waiting for P2 implementation.
"""
class DeliveryService:
    def __init__(self, delivery_repository : DeliveryRepository, driver_repository : DriverRepository, order_service : FakeOrderService):
        self.delivery_repository = delivery_repository
        self.driver_repository = driver_repository
        self.order_service = order_service

    def get_all()
