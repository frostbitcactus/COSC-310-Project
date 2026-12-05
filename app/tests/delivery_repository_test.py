import pytest
from app.repositories.delivery_repository import DeliveryRepository
from app.schemas.delivery import DeliveryStatus, DeliveryUpdating, DeliveryWriting, DeliveryReading

@pytest.fixture
def delivery_repository(tmp_path) -> DeliveryRepository:
    return DeliveryRepository(tmp_path / "deliveries.json")

@pytest.fixture
def delivery(delivery_repository) -> DeliveryReading:
    return delivery_repository.create_delivery("delivery-123456789abcdef",DeliveryWriting(order_id = "order-123456789abcdef"))

def test_get_all_returns_all_deliveries(delivery_repository):
    first_delivery = delivery_repository.create_delivery("delivery-123456789abcdef", DeliveryWriting(order_id = "order-123456789abcdef"))

    second_delivery = delivery_repository.create_delivery("delivery-fedcba987654321", DeliveryWriting(order_id = "order-fedcba987654321"))

    deliveries = delivery_repository.get_all()

    assert len(deliveries) == 2
    assert first_delivery in deliveries
    assert second_delivery in deliveries

def test_get_by_id(delivery_repository, delivery):
    found_delivery = delivery_repository.get_by_id(delivery.id)
    assert found_delivery == delivery

def test_create_delivery(delivery_repository):
    delivery = delivery_repository.create_delivery("delivery-123456789abcdef",DeliveryWriting(order_id = "order-123456789abcdef"))

    assert delivery.id == "delivery-123456789abcdef"
    assert delivery.order_id == "order-123456789abcdef"
    assert delivery.driver_id is None
    assert delivery.status == DeliveryStatus.PENDING


def test_get_by_order_id(delivery_repository, delivery):
    found_delivery = delivery_repository.get_by_order_id(delivery.order_id)

    assert found_delivery == delivery

def test_update_delivery_driver(delivery_repository,delivery):
    updated_delivery = delivery_repository.update_delivery(delivery.id, DeliveryUpdating(driver_id = "driver-123456789abcdef"))

    assert updated_delivery is not None
    assert updated_delivery.driver_id == "driver-123456789abcdef"
    assert updated_delivery.status == DeliveryStatus.PENDING

def test_update_delivery_status(delivery_repository, delivery):
    updated_delivery = delivery_repository.update_delivery(delivery.id, DeliveryUpdating(status = DeliveryStatus.ASSIGNED))

    assert updated_delivery is not None
    assert updated_delivery.status == DeliveryStatus.ASSIGNED
    assert updated_delivery.driver_id is None

def test_update_delivery_not_found(delivery_repository):
    result = delivery_repository.update_delivery("delivery-does-not-exist", DeliveryUpdating(status = DeliveryStatus.DELIVERED))

    assert result is None