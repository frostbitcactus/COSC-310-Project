
import json
from types import SimpleNamespace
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


def _fail_delivery_save(delivery_id, data):
    raise OSError("Storage unavailable")


def _assign(client, delivery_id, headers):
    response = client.patch(
        f"/deliveries/{delivery_id}/assign/driver-123456789abcdef",
        headers=headers
    )
    assert response.status_code == status.HTTP_200_OK


def test_pickup_save_failure_returns_503_and_restores_order(
    client, created_delivery, delivery_setup, manager_headers, monkeypatch
):
    delivery_id = created_delivery["id"]
    _assign(client, delivery_id, manager_headers)
    monkeypatch.setattr(delivery_setup.delivery_repository, "update_delivery", _fail_delivery_save)

    response = client.patch(f"/deliveries/{delivery_id}/pickup", headers=manager_headers)

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.json()["detail"] == "Delivery could not be saved."
    order = delivery_setup.order_service.get_by_id("order-123456789abcdef")
    assert order.order_status == "ready_for_pickup"
    assert delivery_setup.delivery_repository.get_by_id(delivery_id).status == "assigned"


def test_complete_save_failure_returns_503_and_restores_order(
    client, created_delivery, delivery_setup, manager_headers, monkeypatch
):
    delivery_id = created_delivery["id"]
    _assign(client, delivery_id, manager_headers)
    pickup = client.patch(f"/deliveries/{delivery_id}/pickup", headers=manager_headers)
    assert pickup.status_code == status.HTTP_200_OK
    monkeypatch.setattr(delivery_setup.delivery_repository, "update_delivery", _fail_delivery_save)

    response = client.patch(f"/deliveries/{delivery_id}/complete", headers=manager_headers)

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    order = delivery_setup.order_service.get_by_id("order-123456789abcdef")
    assert order.order_status == "out_for_delivery"
    assert delivery_setup.delivery_repository.get_by_id(delivery_id).status == "picked_up"


def test_pickup_returns_503_when_order_cannot_be_restored(
    client, created_delivery, delivery_setup, manager_headers, monkeypatch, tmp_path
):
    delivery_id = created_delivery["id"]
    _assign(client, delivery_id, manager_headers)
    monkeypatch.setattr(delivery_setup.delivery_repository, "update_delivery", _fail_delivery_save)

    def fail_restore(previous, expected, actor):
        raise OSError("Storage unavailable")

    monkeypatch.setattr(delivery_setup.order_service, "restore_after_failure", fail_restore)
    monkeypatch.setattr(delivery_setup, "recovery_path", tmp_path / "recovery.jsonl")

    response = client.patch(f"/deliveries/{delivery_id}/pickup", headers=manager_headers)

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert "recovery record was saved" in response.json()["detail"]


@pytest.fixture
def admin_headers(auth_headers):
    return auth_headers("pakd.admin@example.com")


def test_admin_can_create_and_list_deliveries(client, delivery_setup, admin_headers):
    created = client.post("/orders/order-123456789abcdef/delivery", headers=admin_headers)

    assert created.status_code == status.HTTP_201_CREATED

    response = client.get("/deliveries", headers=admin_headers)

    assert response.status_code == status.HTTP_200_OK
    assert [delivery["id"] for delivery in response.json()] == [created.json()["id"]]


def test_admin_can_assign_pick_up_and_complete_a_delivery(client, created_delivery, delivery_setup, admin_headers):
    delivery_id = created_delivery["id"]
    _assign(client, delivery_id, admin_headers)

    pickup = client.patch(f"/deliveries/{delivery_id}/pickup", headers=admin_headers)
    complete = client.patch(f"/deliveries/{delivery_id}/complete", headers=admin_headers)

    assert pickup.status_code == status.HTTP_200_OK
    assert complete.status_code == status.HTTP_200_OK
    assert complete.json()["status"] == "delivered"
    assert delivery_setup.order_service.get_by_id("order-123456789abcdef").order_status == "delivered"


def test_customer_cannot_list_deliveries(client, created_delivery, auth_headers):
    response = client.get("/deliveries", headers=auth_headers("liam.vance.kelowna@gmail.com"))

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.parametrize("saved_address", ["12 Checkout Road, Kelowna, BC", None])
def test_delivery_customer_uses_saved_address(client, created_delivery, delivery_setup, manager_headers, saved_address):
    service = delivery_setup
    repository = service.order_service.service.service.repository
    orders = repository.load_orders()
    orders[0]["delivery_address"] = saved_address
    repository.orders_path.write_text(json.dumps(orders))
    service.user_repository.get_by_email.return_value = SimpleNamespace(
        email=orders[0]["customer_id"], full_name="Liam Vance", address="99 Changed Profile Road, Kelowna, BC"
    )
    order_before = repository.orders_path.read_bytes()
    response = client.get(f"/deliveries/{created_delivery['id']}/customer", headers=manager_headers)
    if saved_address is None:
        assert response.status_code == 409
        assert response.json()["detail"] == "Saved delivery address is unavailable for this order."
    else:
        assert response.status_code == 200
        assert response.json() == {"id": orders[0]["customer_id"], "name": "Liam Vance", "address": saved_address}
    assert repository.orders_path.read_bytes() == order_before
