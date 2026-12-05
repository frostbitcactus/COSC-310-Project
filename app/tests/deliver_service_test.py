
import json
import pytest

from types import SimpleNamespace
from unittest.mock import MagicMock

from app.schemas.delivery import (
    DeliveryStatus,
    DeliveryUpdating,
    DeliveryWriting
)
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
    InvalidDeliveryStatus,
    RestaurantPermissionDenied
)


class FakeOrderService:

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
        actor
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

RESTAURANT_ID_1 = "restaurant-111111111111111"
RESTAURANT_ID_2 = "restaurant-222222222222222"


@pytest.fixture
def delivery_path(tmp_path):
    return tmp_path / "deliveries.json"


@pytest.fixture
def driver_path(tmp_path):
    path = tmp_path / "drivers.json"

    drivers = [
        {
            "id": DRIVER_ID_1,
            "name": "Driver One"
        },
        {
            "id": DRIVER_ID_2,
            "name": "Driver Two"
        }
    ]

    path.write_text(json.dumps(drivers))

    return path


@pytest.fixture
def delivery_repository(delivery_path):
    return DeliveryRepository(delivery_path)


@pytest.fixture
def driver_repository(driver_path):
    return DriverRepository(driver_path)


@pytest.fixture
def order_service():
    return FakeOrderService()


@pytest.fixture
def user_repository():
    return MagicMock()


@pytest.fixture
def current_manager():
    return SimpleNamespace(
        role="restaurant_manager",
        restaurant_id=RESTAURANT_ID_1
    )


@pytest.fixture
def delivery_service(
    delivery_repository,
    driver_repository,
    order_service,
    user_repository
):
    return DeliveryService(
        delivery_repository,
        driver_repository,
        order_service,
        user_repository
    )


@pytest.fixture
def ready_order(order_service):
    order = Order.model_construct(
        order_id=ORDER_ID_1,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_1
    )

    order_service.add_order(order)

    return order


@pytest.fixture
def placed_order(order_service):
    order = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="placed",
        restaurant_id=RESTAURANT_ID_1
    )

    order_service.add_order(order)

    return order


@pytest.fixture
def sample_delivery(
    delivery_repository,
    ready_order
):
    return delivery_repository.create_delivery(
        DELIVERY_ID,
        DeliveryWriting(order_id=ORDER_ID_1)
    )


def test_create_delivery(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    assert delivery.order_id == ORDER_ID_1
    assert delivery.driver_id is None
    assert delivery.status == DeliveryStatus.PENDING
    assert delivery.id.startswith("delivery-")


def test_create_delivery_order_not_found(
    delivery_service,
    current_manager
):
    with pytest.raises(OrderNotFound):
        delivery_service.create_delivery(
            ORDER_ID_1,
            current_manager
        )


def test_create_delivery_order_not_ready(
    delivery_service,
    placed_order,
    current_manager
):
    with pytest.raises(OrderNotReadyForPickup):
        delivery_service.create_delivery(
            ORDER_ID_2,
            current_manager
        )


def test_create_delivery_duplicate_active_delivery(
    delivery_service,
    ready_order,
    current_manager
):
    delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    with pytest.raises(DeliveryAlreadyExists):
        delivery_service.create_delivery(
            ORDER_ID_1,
            current_manager
        )


def test_create_delivery_allows_different_orders(
    delivery_service,
    order_service,
    current_manager
):
    order_1 = Order.model_construct(
        order_id=ORDER_ID_1,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_1
    )

    order_2 = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_1
    )

    order_service.add_order(order_1)
    order_service.add_order(order_2)

    delivery_1 = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_2 = delivery_service.create_delivery(
        ORDER_ID_2,
        current_manager
    )

    assert delivery_1.order_id != delivery_2.order_id


def test_create_delivery_rejects_other_restaurant(
    delivery_service,
    order_service,
    current_manager
):
    order = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_2
    )

    order_service.add_order(order)

    with pytest.raises(RestaurantPermissionDenied):
        delivery_service.create_delivery(
            ORDER_ID_2,
            current_manager
        )


def test_get_all(
    delivery_service,
    ready_order,
    current_manager
):
    delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    deliveries = delivery_service.get_all(current_manager)

    assert len(deliveries) == 1


def test_get_all_only_returns_own_restaurant_deliveries(
    delivery_service,
    order_service,
    current_manager
):
    own_order = Order.model_construct(
        order_id=ORDER_ID_1,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_1
    )

    other_order = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_2
    )

    order_service.add_order(own_order)
    order_service.add_order(other_order)

    own_delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    other_delivery = delivery_service.delivery_repository.create_delivery(
        "delivery-222222222222222",
        DeliveryWriting(order_id=ORDER_ID_2)
    )

    deliveries = delivery_service.get_all(current_manager)

    assert own_delivery in deliveries
    assert other_delivery not in deliveries


def test_get_by_id(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    result = delivery_service.get_by_id(
        delivery.id,
        current_manager
    )

    assert result == delivery


def test_get_by_id_not_found(
    delivery_service,
    current_manager
):
    with pytest.raises(DeliveryNotFound):
        delivery_service.get_by_id(
            DELIVERY_ID,
            current_manager
        )


def test_get_by_id_rejects_other_restaurant(
    delivery_service,
    order_service,
    current_manager
):
    order = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_2
    )

    order_service.add_order(order)

    delivery = delivery_service.delivery_repository.create_delivery(
        DELIVERY_ID,
        DeliveryWriting(order_id=ORDER_ID_2)
    )

    with pytest.raises(RestaurantPermissionDenied):
        delivery_service.get_by_id(
            delivery.id,
            current_manager
        )


def test_get_by_order_id(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    result = delivery_service.get_by_order_id(
        ORDER_ID_1,
        current_manager
    )

    assert result == delivery


def test_get_by_order_id_not_found(
    delivery_service,
    current_manager
):
    with pytest.raises(DeliveryNotFound):
        delivery_service.get_by_order_id(
            ORDER_ID_1,
            current_manager
        )


def test_assign_driver(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    updated_delivery = delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    assert updated_delivery.driver_id == DRIVER_ID_1
    assert updated_delivery.status == DeliveryStatus.ASSIGNED


def test_assign_driver_delivery_not_found(
    delivery_service,
    current_manager
):
    with pytest.raises(DeliveryNotFound):
        delivery_service.assign_driver(
            DELIVERY_ID,
            DRIVER_ID_1,
            current_manager
        )


def test_assign_driver_not_found(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    with pytest.raises(DriverNotFound):
        delivery_service.assign_driver(
            delivery.id,
            "driver-000000000000000",
            current_manager
        )


def test_assign_driver_already_has_active_delivery(
    delivery_service,
    order_service,
    current_manager
):
    order_1 = Order.model_construct(
        order_id=ORDER_ID_1,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_1
    )

    order_2 = Order.model_construct(
        order_id=ORDER_ID_2,
        order_status="ready_for_pickup",
        restaurant_id=RESTAURANT_ID_1
    )

    order_service.add_order(order_1)
    order_service.add_order(order_2)

    delivery_1 = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_2 = delivery_service.create_delivery(
        ORDER_ID_2,
        current_manager
    )

    delivery_service.assign_driver(
        delivery_1.id,
        DRIVER_ID_1,
        current_manager
    )

    with pytest.raises(DriverAlreadyAssigned):
        delivery_service.assign_driver(
            delivery_2.id,
            DRIVER_ID_1,
            current_manager
        )


def test_assign_driver_can_be_reassigned(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    updated_delivery = delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_2,
        current_manager
    )

    assert updated_delivery.driver_id == DRIVER_ID_2


def test_assign_driver_invalid_status(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    delivery_service.pickup_delivery(
        delivery.id,
        actor=None,
        current_manager=current_manager
    )

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.assign_driver(
            delivery.id,
            DRIVER_ID_2,
            current_manager
        )


def test_pickup_delivery(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    updated_delivery = delivery_service.pickup_delivery(
        delivery.id,
        actor=None,
        current_manager=current_manager
    )

    assert updated_delivery.status == DeliveryStatus.PICKED_UP

    order = delivery_service.order_service.get_by_id(ORDER_ID_1)

    assert order.order_status == "out_for_delivery"


def test_pickup_delivery_not_found(
    delivery_service,
    current_manager
):
    with pytest.raises(DeliveryNotFound):
        delivery_service.pickup_delivery(
            DELIVERY_ID,
            actor=None,
            current_manager=current_manager
        )


def test_pickup_delivery_without_assignment(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.pickup_delivery(
            delivery.id,
            actor=None,
            current_manager=current_manager
        )


def test_pickup_delivery_without_driver(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_service.delivery_repository.update_delivery(
        delivery.id,
        DeliveryUpdating(status=DeliveryStatus.ASSIGNED)
    )

    with pytest.raises(DriverRequired):
        delivery_service.pickup_delivery(
            delivery.id,
            actor=None,
            current_manager=current_manager
        )


def test_pickup_delivery_twice(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    delivery_service.pickup_delivery(
        delivery.id,
        actor=None,
        current_manager=current_manager
    )

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.pickup_delivery(
            delivery.id,
            actor=None,
            current_manager=current_manager
        )


def test_complete_delivery(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    delivery_service.pickup_delivery(
        delivery.id,
        actor=None,
        current_manager=current_manager
    )

    updated_delivery = delivery_service.complete_delivery(
        delivery.id,
        actor=None,
        current_manager=current_manager
    )

    assert updated_delivery.status == DeliveryStatus.DELIVERED

    order = delivery_service.order_service.get_by_id(ORDER_ID_1)

    assert order.order_status == "delivered"


def test_complete_delivery_not_found(
    delivery_service,
    current_manager
):
    with pytest.raises(DeliveryNotFound):
        delivery_service.complete_delivery(
            DELIVERY_ID,
            actor=None,
            current_manager=current_manager
        )


def test_complete_delivery_before_pickup(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.complete_delivery(
            delivery.id,
            actor=None,
            current_manager=current_manager
        )


def test_complete_delivery_twice(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(
        ORDER_ID_1,
        current_manager
    )

    delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    delivery_service.pickup_delivery(
        delivery.id,
        actor=None,
        current_manager=current_manager
    )

    delivery_service.complete_delivery(
        delivery.id,
        actor=None,
        current_manager=current_manager
    )

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.complete_delivery(
            delivery.id,
            actor=None,
            current_manager=current_manager
        )
