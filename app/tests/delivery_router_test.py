
import json
import pytest

from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from fastapi import status

from app.main import app
import app.routes.delivery_router as delivery_router

from app.services.delivery_service import DeliveryService, OrderServiceWrapper

from app.repositories.order_repository import OrderRepository
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.driver_repository import DriverRepository


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def delivery_setup(tmp_path, monkeypatch):
    delivery_repository = DeliveryRepository(
        tmp_path / "deliveries.json"
    )

    drivers_path = tmp_path / "drivers.json"
    drivers_path.write_text(json.dumps([
        {
            "id": "driver-123456789abcdef",
            "name": "Test Driver"
        }
    ]))

    driver_repository = DriverRepository(drivers_path)

    orders_path = tmp_path / "orders.json"

    orders_path.write_text(json.dumps([
        {
            "order_id": "order-123456789abcdef",
            "customer_id": "liam.vance.kelowna@gmail.com",
            "restaurant_id": "rest-69dccb8159c94eb",
            "creation_time": "2026-01-01T00:00:00Z",
            "total_price": 25.0,
            "order_status": "ready_for_pickup",
            "items": [
                {
                    "name": "Burger",
                    "item_id": "menu-123456789abcdef",
                    "quantity": 1,
                    "unit_price": 25.0
                }
            ]
        }
    ]))

    order_service = OrderServiceWrapper(
        OrderRepository(orders_path)
    )

    user_repository = MagicMock()

    service = DeliveryService(
        delivery_repository,
        driver_repository,
        order_service,
        user_repository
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

    assert response.status_code == status.HTTP_201_CREATED

    return response.json()


def test_create_delivery(client, delivery_setup, manager_headers):
    response = client.post(
        "/orders/order-123456789abcdef/delivery",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["order_id"] == "order-123456789abcdef"
    assert response.json()["driver_id"] is None
    assert response.json()["status"] == "pending"


def test_get_all_deliveries(client, created_delivery, manager_headers):
    response = client.get(
        "/deliveries",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1


def test_get_delivery_by_id(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.get(
        f"/deliveries/{delivery_id}",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == delivery_id


def test_get_delivery_by_order_id(client, created_delivery, manager_headers):
    response = client.get(
        "/orders/order-123456789abcdef/delivery",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["order_id"] == "order-123456789abcdef"


def test_assign_driver(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["driver_id"] == "driver-123456789abcdef"
    assert response.json()["status"] == "assigned"


def test_pickup_delivery(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    assign_response = client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert assign_response.status_code == status.HTTP_200_OK

    response = client.patch(
        f"/deliveries/{delivery_id}/pickup",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "picked_up"


def test_complete_delivery(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    assign_response = client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert assign_response.status_code == status.HTTP_200_OK

    pickup_response = client.patch(
        f"/deliveries/{delivery_id}/pickup",
        headers=manager_headers
    )

    assert pickup_response.status_code == status.HTTP_200_OK

    response = client.patch(
        f"/deliveries/{delivery_id}/complete",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "delivered"


def test_create_delivery_order_not_found(client, delivery_setup, manager_headers):
    response = client.post(
        "/orders/nonexistent-order/delivery",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_create_duplicate_delivery(client, created_delivery, manager_headers):
    response = client.post(
        "/orders/order-123456789abcdef/delivery",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_409_CONFLICT


def test_get_delivery_not_found(client, delivery_setup, manager_headers):
    response = client.get(
        "/deliveries/nonexistent-delivery",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_get_delivery_by_order_id_not_found(client, delivery_setup, manager_headers):
    response = client.get(
        "/orders/order-123456789abcdef/delivery",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_assign_driver_not_found(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/assign/nonexistent-driver",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_assign_driver_delivery_not_found(client, delivery_setup, manager_headers):
    response = client.patch(
        "/deliveries/nonexistent-delivery/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_assign_driver_already_assigned(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    first_response = client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert first_response.status_code == status.HTTP_200_OK

    response = client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_200_OK


def test_pickup_delivery_without_driver(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/pickup",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_409_CONFLICT


def test_pickup_delivery_invalid_status(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/pickup",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_409_CONFLICT


def test_complete_delivery_before_pickup(client, created_delivery, manager_headers):
    delivery_id = created_delivery["id"]

    response = client.patch(
        f"/deliveries/{delivery_id}/complete",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_409_CONFLICT


def test_pickup_delivery_not_found(client, delivery_setup, manager_headers):
    response = client.patch(
        "/deliveries/nonexistent-delivery/pickup",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_complete_delivery_not_found(client, delivery_setup, manager_headers):
    response = client.patch(
        "/deliveries/nonexistent-delivery/complete",
        headers=manager_headers
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_create_delivery_unauthenticated(client, delivery_setup):
    response = client.post(
        "/orders/order-123456789abcdef/delivery"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_create_delivery_customer_forbidden(client, delivery_setup, auth_headers):
    headers = auth_headers("liam.vance.kelowna@gmail.com")

    response = client.post(
        "/orders/order-123456789abcdef/delivery",
        headers=headers
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_get_delivery_requires_auth(client, created_delivery):
    delivery_id = created_delivery["id"]

    response = client.get(
        f"/deliveries/{delivery_id}"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_delivery_by_order_requires_auth(client):
    response = client.get(
        "/orders/order-123456789abcdef/delivery"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_customer_cannot_view_other_customer_delivery(client, created_delivery, auth_headers):
    headers = auth_headers("alex.customer@example.com")

    delivery_id = created_delivery["id"]

    response = client.get(
        f"/deliveries/{delivery_id}",
        headers=headers
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_owner_customer_can_view_delivery(client, created_delivery, auth_headers):
    headers = auth_headers("liam.vance.kelowna@gmail.com")

    delivery_id = created_delivery["id"]

    response = client.get(
        f"/deliveries/{delivery_id}",
        headers=headers
    )

    assert response.status_code == status.HTTP_200_OK
