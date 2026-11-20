import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.repositories.order_repository import OrderRepository
from app.routes.order_router import create_order_router

ORDER_ID = "order-0123456789abcde"
OTHER_ORDER_ID = "order-abcdef012345678"


@pytest.fixture
def order_path(tmp_path):
    path = tmp_path / "orders.json"
    order = {
        "order_id": ORDER_ID,
        "customer_id": "customer-1",
        "restaurant_id": "rest-0123456789abcde",
        "creation_time": "2026-11-15T18:00:00Z",
        "total_price": 24.0,
        "order_status": "placed",
        "items": [{"item_id": "menu-0123456789abcde", "name": "Cheese Pizza", "quantity": 2, "unit_price": 12.0}],
    }
    OrderRepository(path).save_orders([
        order,
        {**order, "order_id": OTHER_ORDER_ID, "customer_id": "customer-2"},
    ])
    return path


@pytest.fixture
def make_client(order_path):
    def make(customer_id):
        app = FastAPI()
        app.include_router(create_order_router(OrderRepository(order_path), lambda: customer_id))
        return TestClient(app)
    return make


def test_history_lists_only_the_signed_in_customers_orders(make_client):
    with make_client("customer-1") as client:
        response = client.get("/orders")
    assert response.status_code == 200
    assert [order["order_id"] for order in response.json()] == [ORDER_ID]


def test_order_details_read_saved_snapshot_from_reopened_storage(make_client):
    with make_client("customer-1") as client:
        response = client.get(f"/orders/{ORDER_ID}")
    assert response.status_code == 200
    assert response.json()["items"] == [
        {"item_id": "menu-0123456789abcde", "name": "Cheese Pizza", "quantity": 2, "unit_price": 12.0},
    ]


def test_cannot_read_another_customers_order(make_client):
    with make_client("customer-1") as client:
        assert client.get(f"/orders/{OTHER_ORDER_ID}").status_code == 403


def test_unknown_order_returns_404(make_client):
    with make_client("customer-1") as client:
        assert client.get("/orders/order-fffffffffffffff").status_code == 404


def test_customer_without_orders_gets_an_empty_history(make_client):
    with make_client("customer-3") as client:
        response = client.get("/orders")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("path", ["/orders", f"/orders/{ORDER_ID}"])
def test_anonymous_requests_are_rejected(make_client, path):
    with make_client(None) as client:
        assert client.get(path).status_code == 401
