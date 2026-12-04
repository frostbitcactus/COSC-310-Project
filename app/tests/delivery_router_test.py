import json
import pytest

from fastapi.testclient import TestClient

from app.main import app
import app.routes.delivery_router as delivery_router

from app.services.delivery_service import DeliveryService, FakeOrderService
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository
from app.schemas.order import Order


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def delivery_setup(tmp_path, monkeypatch):
    delivery_repository = DeliveryRepository(tmp_path / "deliveries.json")

    drivers_path = tmp_path / "drivers.json"
    drivers_path.write_text(json.dumps([
        {
            "id": "driver-123456789abcdef",
            "name": "Test Driver"
        }
    ]))

    driver_repository = DriverRepository(drivers_path)

    order_service = FakeOrderService()
    order_service.add_order(
        Order.model_construct(
            order_id="order-123456789abcdef",
            order_status="ready_for_pickup"
        )
    )

    service = DeliveryService(
        delivery_repository,
        driver_repository,
        order_service
    )

    monkeypatch.setattr(
        delivery_router,
        "_deliver_service",
        lambda: service
    )

    return service


@pytest.fixture
def manager_headers(auth_headers):
    return auth_headers("noah.lindqvist.yeg@gmail.com")


@pytest.fixture
def created_delivery(client, delivery_setup, manager_headers):
    response = client.post(
        "/orders/order-123456789abcdef/delivery",
        headers=manager_headers
    )

    assert response.status_code == 201
    return response.json()


def test_create_delivery(client, delivery_setup, manager_headers):
    response = client.post(
        "/orders/order-123456789abcdef/delivery",
        headers=manager_headers
    )

    assert response.status_code == 201
    assert response.json()["order_id"] == "order-123456789abcdef"
    assert response.json()["driver_id"] is None
    assert response.json()["status"] == "pending"


def test_get_all_deliveries(client, created_delivery):
    response = client.get("/deliveries")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_delivery_by_id(client, created_delivery):
    delivery_id = created_delivery["id"]

    response = client.get(f"/deliveries/{delivery_id}")

    assert response.status_code == 200
    assert response.json()["id"] == delivery_id


def test_get_delivery_by_order_id(client, created_delivery):
    response = client.get(
        "/orders/order-123456789abcdef/delivery"
    )

    assert response.status_code == 200
    assert response.json()["order_id"] == "order-123456789abcdef"


def test_assign_driver(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert response.status_code == 200
    assert response.json()["driver_id"] == "driver-123456789abcdef"
    assert response.json()["status"] == "assigned"


def test_pickup_delivery(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    response = client.patch(
        f"/deliveries/{delivery_id}/pickup",
        headers=manager_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "picked_up"


def test_complete_delivery(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    client.patch(
        f"/deliveries/{delivery_id}/pickup",
        headers=manager_headers
    )

    response = client.patch(
        f"/deliveries/{delivery_id}/complete",
        headers=manager_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "delivered"


def test_create_delivery_order_not_found(client, delivery_setup, manager_headers):
    response = client.post(
        "/orders/nonexistent-order/delivery",
        headers=manager_headers
    )

    assert response.status_code == 404


def test_create_delivery_order_not_ready(client, delivery_setup, manager_headers):
    delivery_setup.order_service.add_order(
        Order.model_construct(
            order_id="order-not-ready",
            order_status="preparing"
        )
    )

    response = client.post(
        "/orders/order-not-ready/delivery",
        headers=manager_headers
    )

    assert response.status_code == 409


def test_create_duplicate_delivery(client, created_delivery, manager_headers):
    response = client.post(
        "/orders/order-123456789abcdef/delivery",
        headers=manager_headers
    )

    assert response.status_code == 409


def test_get_delivery_not_found(client, delivery_setup):
    response = client.get("/deliveries/nonexistent-delivery")

    assert response.status_code == 404


def test_get_delivery_by_order_id_not_found(client, delivery_setup):
    response = client.get(
        "/orders/order-123456789abcdef/delivery"
    )

    assert response.status_code == 404


def test_assign_driver_not_found(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/assign/nonexistent-driver",
        headers=manager_headers
    )

    assert response.status_code == 404


def test_assign_driver_delivery_not_found(client, delivery_setup, manager_headers):
    response = client.patch(
        "/deliveries/nonexistent-delivery/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert response.status_code == 404


def test_assign_driver_already_assigned(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    response = client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert response.status_code == 200


def test_pickup_delivery_without_driver(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/pickup",
        headers=manager_headers
    )

    assert response.status_code == 409


def test_pickup_delivery_invalid_status(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/pickup",
        headers=manager_headers
    )

    assert response.status_code == 409


def test_complete_delivery_before_pickup(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/complete",
        headers=manager_headers
    )

    assert response.status_code == 409


def test_pickup_delivery_not_found(client, delivery_setup, manager_headers):
    response = client.patch(
        "/deliveries/nonexistent-delivery/pickup",
        headers=manager_headers
    )

    assert response.status_code == 404


def test_complete_delivery_not_found(client, delivery_setup, manager_headers):
    response = client.patch(
        "/deliveries/nonexistent-delivery/complete",
        headers=manager_headers
    )

    assert response.status_code == 404


def test_create_delivery_unauthenticated(client, delivery_setup):
    response = client.post(
        "/orders/order-123456789abcdef/delivery"
    )

    assert response.status_code == 401


def test_create_delivery_customer_forbidden(client, delivery_setup, auth_headers):
    headers = auth_headers("liam.vance.kelowna@gmail.com")

    response = client.post(
        "/orders/order-123456789abcdef/delivery",
        headers=headers
    )

    assert response.status_code == 403

