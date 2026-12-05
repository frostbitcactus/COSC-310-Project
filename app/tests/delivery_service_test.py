
import json
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.schemas.delivery import (
    DeliveryStatus,
    DeliveryUpdating,
    DeliveryWriting
)
from app.schemas.order import Order
from app.schemas.order_item import OrderItem

from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository
from app.repositories.order_repository import OrderRepository

from app.services.order_service import OrderService
from app.services.delivery_service import (
    DeliveryService,
    OrderNotFound,
    DriverNotFound,
    OrderNotReadyForPickup,
    DeliveryAlreadyExists,
    DriverAlreadyAssigned,
    DriverRequired,
    InvalidDeliveryStatus,
    RestaurantPermissionDenied,
    DeliveryPersistenceFailed,
    DeliveryRecoveryFailed
)


ORDER_ID_1 = "order-111111111111111"
ORDER_ID_2 = "order-222222222222222"

DELIVERY_ID = "delivery-111111111111111"

DRIVER_ID_1 = "driver-111111111111111"
DRIVER_ID_2 = "driver-222222222222222"

RESTAURANT_ID_1 = "rest-111111111111111"
RESTAURANT_ID_2 = "rest-222222222222222"


def make_order(order_id, status, restaurant_id=RESTAURANT_ID_1):
    return Order(
        order_id=order_id,
        customer_id="customer@example.com",
        restaurant_id=restaurant_id,
        creation_time=datetime.now(timezone.utc),
        total_price=10.00,
        order_status=status,
        items=[
            OrderItem(
                name="Test Item",
                item_id="menu-111111111111111",
                quantity=1,
                unit_price=10.00
            )
        ]
    )


@pytest.fixture
def delivery_path(tmp_path):
    return tmp_path / "deliveries.json"


@pytest.fixture
def driver_path(tmp_path):
    path = tmp_path / "drivers.json"

    path.write_text(json.dumps([
        {"id": DRIVER_ID_1, "name": "Driver One"},
        {"id": DRIVER_ID_2, "name": "Driver Two"}
    ]))

    return path


@pytest.fixture
def order_path(tmp_path):
    return tmp_path / "orders.json"


@pytest.fixture
def delivery_repository(delivery_path):
    return DeliveryRepository(delivery_path)


@pytest.fixture
def driver_repository(driver_path):
    return DriverRepository(driver_path)


@pytest.fixture
def order_repository(order_path):
    return OrderRepository(order_path)


@pytest.fixture
def order_service(order_repository):
    return OrderService(order_repository).for_delivery()


@pytest.fixture
def user_repository():
    return MagicMock()


@pytest.fixture
def current_manager():
    return SimpleNamespace(
        role="restaurant_manager",
        restaurant_id=RESTAURANT_ID_1,
        active=True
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
def ready_order(order_repository):
    order = make_order(ORDER_ID_1, "ready_for_pickup")
    order_repository.save_orders([order.model_dump(mode="json")])
    return order


@pytest.fixture
def placed_order(order_repository):
    order = make_order(ORDER_ID_2, "placed")
    order_repository.save_orders([order.model_dump(mode="json")])
    return order


def test_create_delivery(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    assert delivery.order_id == ORDER_ID_1
    assert delivery.driver_id is None
    assert delivery.status == DeliveryStatus.PENDING
    assert delivery.id.startswith("delivery-")


def test_create_delivery_order_not_found(delivery_service, current_manager):
    with pytest.raises(OrderNotFound):
        delivery_service.create_delivery(ORDER_ID_1, current_manager)


def test_create_delivery_order_not_ready(delivery_service, placed_order, current_manager):
    with pytest.raises(OrderNotReadyForPickup):
        delivery_service.create_delivery(ORDER_ID_2, current_manager)


def test_create_delivery_duplicate_active_delivery(
    delivery_service,
    ready_order,
    current_manager
):
    delivery_service.create_delivery(ORDER_ID_1, current_manager)

    with pytest.raises(DeliveryAlreadyExists):
        delivery_service.create_delivery(ORDER_ID_1, current_manager)


def test_create_delivery_allows_different_orders(
    delivery_service,
    order_repository,
    current_manager
):
    order_1 = make_order(ORDER_ID_1, "ready_for_pickup")
    order_2 = make_order(ORDER_ID_2, "ready_for_pickup")

    order_repository.save_orders([
        order_1.model_dump(mode="json"),
        order_2.model_dump(mode="json")
    ])

    delivery_1 = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_2 = delivery_service.create_delivery(ORDER_ID_2, current_manager)

    assert delivery_1.order_id != delivery_2.order_id


def test_create_delivery_rejects_other_restaurant(
    delivery_service,
    order_repository,
    current_manager
):
    order = make_order(ORDER_ID_2, "ready_for_pickup", RESTAURANT_ID_2)
    order_repository.save_orders([order.model_dump(mode="json")])

    with pytest.raises(RestaurantPermissionDenied):
        delivery_service.create_delivery(ORDER_ID_2, current_manager)


def test_get_all(delivery_service, ready_order, current_manager):
    delivery_service.create_delivery(ORDER_ID_1, current_manager)

    deliveries = delivery_service.get_all(current_manager)

    assert len(deliveries) == 1


def test_get_all_only_returns_own_restaurant_deliveries(
    delivery_service,
    order_repository,
    current_manager
):
    own_order = make_order(ORDER_ID_1, "ready_for_pickup")
    other_order = make_order(ORDER_ID_2, "ready_for_pickup", RESTAURANT_ID_2)

    order_repository.save_orders([
        own_order.model_dump(mode="json"),
        other_order.model_dump(mode="json")
    ])

    own_delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    other_delivery = delivery_service.delivery_repository.create_delivery(
        "delivery-222222222222222",
        DeliveryWriting(order_id=ORDER_ID_2)
    )

    deliveries = delivery_service.get_all(current_manager)

    assert own_delivery in deliveries
    assert other_delivery not in deliveries


def test_get_by_id(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    result = delivery_service.get_by_id(delivery.id, current_manager)

    assert result == delivery


def test_get_by_id_not_found(delivery_service, current_manager):
    from app.services.delivery_service import DeliveryNotFound

    with pytest.raises(DeliveryNotFound):
        delivery_service.get_by_id(DELIVERY_ID, current_manager)


def test_get_by_id_rejects_other_restaurant(
    delivery_service,
    order_repository,
    current_manager
):
    order = make_order(ORDER_ID_2, "ready_for_pickup", RESTAURANT_ID_2)
    order_repository.save_orders([order.model_dump(mode="json")])

    delivery = delivery_service.delivery_repository.create_delivery(
        DELIVERY_ID,
        DeliveryWriting(order_id=ORDER_ID_2)
    )

    with pytest.raises(RestaurantPermissionDenied):
        delivery_service.get_by_id(delivery.id, current_manager)


def test_get_by_order_id(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    result = delivery_service.get_by_order_id(ORDER_ID_1, current_manager)

    assert result == delivery


def test_get_by_order_id_not_found(delivery_service, current_manager):
    from app.services.delivery_service import DeliveryNotFound

    with pytest.raises(DeliveryNotFound):
        delivery_service.get_by_order_id(ORDER_ID_1, current_manager)


def test_assign_driver(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    updated_delivery = delivery_service.assign_driver(
        delivery.id,
        DRIVER_ID_1,
        current_manager
    )

    assert updated_delivery.driver_id == DRIVER_ID_1
    assert updated_delivery.status == DeliveryStatus.ASSIGNED


def test_assign_driver_delivery_not_found(delivery_service, current_manager):
    from app.services.delivery_service import DeliveryNotFound

    with pytest.raises(DeliveryNotFound):
        delivery_service.assign_driver(DELIVERY_ID, DRIVER_ID_1, current_manager)


def test_assign_driver_not_found(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    with pytest.raises(DriverNotFound):
        delivery_service.assign_driver(
            delivery.id,
            "driver-000000000000000",
            current_manager
        )


def test_assign_driver_already_has_active_delivery(
    delivery_service,
    order_repository,
    current_manager
):
    order_1 = make_order(ORDER_ID_1, "ready_for_pickup")
    order_2 = make_order(ORDER_ID_2, "ready_for_pickup")

    order_repository.save_orders([
        order_1.model_dump(mode="json"),
        order_2.model_dump(mode="json")
    ])

    delivery_1 = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_2 = delivery_service.create_delivery(ORDER_ID_2, current_manager)

    delivery_service.assign_driver(delivery_1.id, DRIVER_ID_1, current_manager)

    with pytest.raises(DriverAlreadyAssigned):
        delivery_service.assign_driver(delivery_2.id, DRIVER_ID_1, current_manager)


def test_assign_driver_can_be_reassigned(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)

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
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)

    delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.assign_driver(delivery.id, DRIVER_ID_2, current_manager)


def test_pickup_delivery(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)

    updated_delivery = delivery_service.pickup_delivery(
        delivery.id,
        current_manager,
        current_manager
    )

    assert updated_delivery.status == DeliveryStatus.PICKED_UP
    assert delivery_service.order_service.get_by_id(ORDER_ID_1).order_status == "out_for_delivery"


def test_pickup_delivery_not_found(delivery_service, current_manager):
    from app.services.delivery_service import DeliveryNotFound

    with pytest.raises(DeliveryNotFound):
        delivery_service.pickup_delivery(DELIVERY_ID, current_manager, current_manager)


def test_pickup_delivery_without_assignment(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)


def test_pickup_delivery_without_driver(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)

    delivery_service.delivery_repository.update_delivery(
        delivery.id,
        DeliveryUpdating(status=DeliveryStatus.ASSIGNED)
    )

    with pytest.raises(DriverRequired):
        delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)


def test_pickup_delivery_twice(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)

    delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)


def test_complete_delivery(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)
    delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)

    updated_delivery = delivery_service.complete_delivery(
        delivery.id,
        current_manager,
        current_manager
    )

    assert updated_delivery.status == DeliveryStatus.DELIVERED
    assert delivery_service.order_service.get_by_id(ORDER_ID_1).order_status == "delivered"


def test_complete_delivery_not_found(delivery_service, current_manager):
    from app.services.delivery_service import DeliveryNotFound

    with pytest.raises(DeliveryNotFound):
        delivery_service.complete_delivery(DELIVERY_ID, current_manager, current_manager)


def test_complete_delivery_before_pickup(
    delivery_service,
    ready_order,
    current_manager
):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.complete_delivery(delivery.id, current_manager, current_manager)


def test_complete_delivery_twice(delivery_service, ready_order, current_manager):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)
    delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)
    delivery_service.complete_delivery(delivery.id, current_manager, current_manager)

    with pytest.raises(InvalidDeliveryStatus):
        delivery_service.complete_delivery(delivery.id, current_manager, current_manager)


def test_pickup_delivery_restores_order_when_delivery_save_fails(
    delivery_service,
    ready_order,
    current_manager,
    monkeypatch
):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)

    def fail_update(*args, **kwargs):
        raise OSError("Delivery file could not be saved.")

    monkeypatch.setattr(
        delivery_service.delivery_repository,
        "update_delivery",
        fail_update
    )

    with pytest.raises(DeliveryPersistenceFailed):
        delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)

    restored_order = delivery_service.order_service.get_by_id(ORDER_ID_1)
    unchanged_delivery = delivery_service.delivery_repository.get_by_id(delivery.id)

    assert restored_order.order_status == "ready_for_pickup"
    assert unchanged_delivery.status == DeliveryStatus.ASSIGNED


def test_pickup_delivery_reports_failed_order_restoration(
    delivery_service,
    ready_order,
    current_manager,
    monkeypatch
):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)

    def fail_restore(*args, **kwargs):
        raise OSError("Order restoration failed.")

    monkeypatch.setattr(
        delivery_service.order_service,
        "restore_after_failure",
        fail_restore
    )

    def fail_update(*args, **kwargs):
        raise OSError("Delivery file could not be saved.")

    monkeypatch.setattr(
        delivery_service.delivery_repository,
        "update_delivery",
        fail_update
    )

    with pytest.raises(DeliveryRecoveryFailed):
        delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)

    assert delivery_service.order_service.get_by_id(ORDER_ID_1).order_status == "out_for_delivery"
    assert delivery_service.delivery_repository.get_by_id(delivery.id).status == DeliveryStatus.ASSIGNED


def test_complete_delivery_restores_order_when_delivery_save_fails(
    delivery_service,
    ready_order,
    current_manager,
    monkeypatch
):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)
    delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)

    def fail_update(*args, **kwargs):
        raise OSError("Delivery file could not be saved.")

    monkeypatch.setattr(
        delivery_service.delivery_repository,
        "update_delivery",
        fail_update
    )

    with pytest.raises(DeliveryPersistenceFailed):
        delivery_service.complete_delivery(delivery.id, current_manager, current_manager)

    restored_order = delivery_service.order_service.get_by_id(ORDER_ID_1)
    unchanged_delivery = delivery_service.delivery_repository.get_by_id(delivery.id)

    assert restored_order.order_status == "out_for_delivery"
    assert unchanged_delivery.status == DeliveryStatus.PICKED_UP


def test_complete_delivery_reports_failed_order_restoration(
    delivery_service,
    ready_order,
    current_manager,
    monkeypatch
):
    delivery = delivery_service.create_delivery(ORDER_ID_1, current_manager)
    delivery_service.assign_driver(delivery.id, DRIVER_ID_1, current_manager)
    delivery_service.pickup_delivery(delivery.id, current_manager, current_manager)

    def fail_restore(*args, **kwargs):
        raise OSError("Order restoration failed.")

    monkeypatch.setattr(
        delivery_service.order_service,
        "restore_after_failure",
        fail_restore
    )

    def fail_update(*args, **kwargs):
        raise OSError("Delivery file could not be saved.")

    monkeypatch.setattr(
        delivery_service.delivery_repository,
        "update_delivery",
        fail_update
    )

    with pytest.raises(DeliveryRecoveryFailed):
        delivery_service.complete_delivery(delivery.id, current_manager, current_manager)

    assert delivery_service.order_service.get_by_id(ORDER_ID_1).order_status == "delivered"
    assert delivery_service.delivery_repository.get_by_id(delivery.id).status == DeliveryStatus.PICKED_UP
