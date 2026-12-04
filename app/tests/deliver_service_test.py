import pytest
import json

from app.schemas.delivery import DeliveryStatus, DeliveryUpdating, DeliveryWriting
from app.schemas.order import Order
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository
from app.services.delivery_service import (
    DeliveryService,
    DeliveryNotFound,
    OrderNotFound,
    DriverNotFound,
    OrderNotReadyForPickup,
    DeliveryAlreadyExists,
    DriverAlreadyAssigned,
    DriverRequired,
    InvalidDeliveryStatus
)

"""TODO REPLACE once OrderService is implemented"""
class TestOrderService:
    def __init__(self):
        self.orders: dict[str, Order] = {}

    def add_order(self, order: Order) -> None:
        self.orders[order.order_id] = order

    def get_by_id(self, order_id: str) -> Order | None:
        return self.orders.get(order_id)

    def transition(
        self,
        order_id: str,
        new_status: str,
        actor,
    ) -> Order | None:
        order = self.orders.get(order_id)

        if order is None:
            return None

        updated = order.model_copy(
            update={"order_status": new_status}
        )

        self.orders[order_id] = updated

        return updated


ORDER_ID_1 = "order-111111111111111"
ORDER_ID_2 = "order-222222222222222"

DELIVERY_ID = "delivery-111111111111111"

DRIVER_ID_1 = "driver-111111111111111"
DRIVER_ID_2 = "driver-222222222222222"




@pytest.fixture
def delivery_path(tmp_path):
    return tmp_path / "deliveries.json"


@pytest.fixture
def driver_path(tmp_path):
    return tmp_path / "drivers.json"


@pytest.fixture
def delivery_repository(delivery_path):
    return DeliveryRepository(delivery_path)


@pytest.fixture
def driver_repository(driver_path):
    drivers = [
        {"id": DRIVER_ID_1},
        {"id": DRIVER_ID_2}
    ]

    driver_path.write_text(json.dumps(drivers))
    return DriverRepository(driver_path)


@pytest.fixture
def order_service():
    return TestOrderService()


@pytest.fixture
def delivery_service(delivery_repository, driver_repository, order_service):
    return DeliveryService(
        delivery_repository,
        driver_repository,
        order_service
    )


@pytest.fixture
def ready_order(order_service):
    order = Order.model_construct(
        order_id=ORDER_ID_1,
        order_status="ready_for_pickup"
    )

    order_service.add_order(order)
    return order


@pytest.fixture
def placed_order(order_service):
    order = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="placed"
    )

    order_service.add_order(order)
    return order


@pytest.fixture
def sample_delivery(delivery_repository, ready_order):
    return delivery_repository.create_delivery(
        DELIVERY_ID,
        DeliveryWriting(order_id=ORDER_ID_1)
    )




def test_create_delivery(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    assert delivery.order_id == ORDER_ID_1
    assert delivery.driver_id is None
    assert delivery.status == DeliveryStatus.PENDING
    assert delivery.id.startswith("delivery-")


def test_create_delivery_order_not_found(delivery_service):
    with pytest.raises(OrderNotFound):
        delivery_service.create_delivery(ORDER_ID_1)


def test_create_delivery_order_not_ready(delivery_service, placed_order):
    with pytest.raises(OrderNotReadyForPickup):
        delivery_service.create_delivery(ORDER_ID_2)


def test_create_delivery_duplicate_active_delivery(delivery_service, ready_order):
    delivery_service.create_delivery(ORDER_ID_1)

    with pytest.raises(DeliveryAlreadyExists):
        delivery_service.create_delivery(ORDER_ID_1)


def test_create_delivery_allows_different_orders(delivery_service, order_service):
    order_1 = Order.model_construct(
        order_id=ORDER_ID_1,
        order_status="ready_for_pickup"
    )

    order_2 = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="ready_for_pickup"
    )

    order_service.add_order(order_1)
    order_service.add_order(order_2)

    delivery_1 = delivery_service.create_delivery(ORDER_ID_1)
    delivery_2 = delivery_service.create_delivery(ORDER_ID_2)

    assert delivery_1.order_id != delivery_2.order_id



def test_get_all(delivery_service, ready_order):
    delivery_service.create_delivery(ORDER_ID_1)

    deliveries = delivery_service.get_all()

    assert len(deliveries) == 1


def test_get_by_id(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    result = delivery_service.get_by_id(delivery.id)

    assert result == delivery


def test_get_by_id_not_found(delivery_service):
    with pytest.raises(DeliveryNotFound):
        delivery_service.get_by_id(DELIVERY_ID)


def test_get_by_order_id(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    result = delivery_service.get_by_order_id(ORDER_ID_1)

    assert result == delivery


def test_get_by_order_id_not_found(delivery_service):
    with pytest.raises(DeliveryNotFound):
        delivery_service.get_by_order_id(ORDER_ID_1)




def test_assign_driver(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    updated_delivery = delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1
    )

    assert updated_delivery.driver_id == DRIVER_ID_1
    assert updated_delivery.status == DeliveryStatus.ASSIGNED


def test_assign_driver_delivery_not_found(delivery_service):
    with pytest.raises(DeliveryNotFound):
        delivery_service.assign_driver(DELIVERY_ID, DRIVER_ID_1)


def test_assign_driver_not_found(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    with pytest.raises(DriverNotFound):
        delivery_service.assign_driver(delivery.id, "driver-000000000000000")


def test_assign_driver_already_has_active_delivery(delivery_service, order_service):
    order_1 = Order.model_construct(
        order_id=ORDER_ID_1,
        order_status="ready_for_pickup"
    )

    order_2 = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="ready_for_pickup"
    )

    order_service.add_order(order_1)
    order_service.add_order(order_2)

    delivery_1 = delivery_service.create_delivery(ORDER_ID_1)
    delivery_2 = delivery_service.create_delivery(ORDER_ID_2)

    delivery_service.assign_driver(delivery_1.id, DRIVER_ID_1)

    with pytest.raises(DriverAlreadyAssigned):
        delivery_service.assign_driver(delivery_2.id, DRIVER_ID_1)


def test_assign_driver_can_be_reassigned(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    delivery_service.assign_driver(delivery.id, DRIVER_ID_1)

    updated_delivery = delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_2
    )

    assert updated_delivery.driver_id == DRIVER_ID_2


def test_assign_driver_invalid_status(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    delivery_service.assign_driver(delivery.id, DRIVER_ID_1)
    delivery_service.pickup_delivery(delivery.id, actor=None)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.assign_driver(delivery.id, DRIVER_ID_2)




def test_pickup_delivery(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    delivery_service.assign_driver(delivery.id, DRIVER_ID_1)

    updated_delivery = delivery_service.pickup_delivery(
        delivery.id,
        actor=None
    )

    assert updated_delivery.status == DeliveryStatus.PICKED_UP

    order = delivery_service.order_service.get_by_id(ORDER_ID_1)
    assert order.order_status == "out_for_delivery"


def test_pickup_delivery_not_found(delivery_service):
    with pytest.raises(DeliveryNotFound):
        delivery_service.pickup_delivery(DELIVERY_ID, actor=None)


def test_pickup_delivery_without_assignment(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.pickup_delivery(delivery.id, actor=None)


def test_pickup_delivery_without_driver(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    delivery_service.delivery_repository.update_delivery(
        delivery.id,
        DeliveryUpdating(status=DeliveryStatus.ASSIGNED)
    )

    with pytest.raises(DriverRequired):
        delivery_service.pickup_delivery(delivery.id, actor=None)


def test_pickup_delivery_twice(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    delivery_service.assign_driver(delivery.id, DRIVER_ID_1)
    delivery_service.pickup_delivery(delivery.id, actor=None)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.pickup_delivery(delivery.id, actor=None)




def test_complete_delivery(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    delivery_service.assign_driver(delivery.id, DRIVER_ID_1)
    delivery_service.pickup_delivery(delivery.id, actor=None)

    updated_delivery = delivery_service.complete_delivery(
        delivery.id,
        actor=None
    )

    assert updated_delivery.status == DeliveryStatus.DELIVERED

    order = delivery_service.order_service.get_by_id(ORDER_ID_1)
    assert order.order_status == "delivered"


def test_complete_delivery_not_found(delivery_service):
    with pytest.raises(DeliveryNotFound):
        delivery_service.complete_delivery(DELIVERY_ID, actor=None)


def test_complete_delivery_before_pickup(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    delivery_service.assign_driver(delivery.id, DRIVER_ID_1)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.complete_delivery(delivery.id, actor=None)


def test_complete_delivery_twice(delivery_service, ready_order):
    delivery = delivery_service.create_delivery(ORDER_ID_1)

    delivery_service.assign_driver(delivery.id, DRIVER_ID_1)
    delivery_service.pickup_delivery(delivery.id, actor=None)
    delivery_service.complete_delivery(delivery.id, actor=None)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.complete_delivery(delivery.id, actor=None)