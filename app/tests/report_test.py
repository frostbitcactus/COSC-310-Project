import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.order_repository import OrderRepository
from app.services.report_service import ReportService

PIZZA_PLACE = "rest-111111111111111"
NOODLE_BAR = "rest-222222222222222"


def _order(number, restaurant_id, status, total, items, restaurant_name=None):
    record = {
        "order_id": f"order-{number:015x}",
        "customer_id": "liam.vance.kelowna@gmail.com",
        "restaurant_id": restaurant_id,
        "creation_time": "2026-12-01T18:00:00Z",
        "total_price": total,
        "order_status": status,
        "items": [
            {"item_id": item_id, "name": name, "quantity": quantity, "unit_price": 10.0}
            for item_id, name, quantity in items
        ],
    }
    if restaurant_name is not None:
        record["restaurant_name"] = restaurant_name
    return record


@pytest.fixture
def orders_path(tmp_path, monkeypatch):
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([
        _order(1, PIZZA_PLACE, "delivered", 20.10, [("menu-aaaaaaaaaaaaaaa", "Pizza", 2)], "Pizza Place"),
        _order(2, PIZZA_PLACE, "delivered", 10.20, [("menu-bbbbbbbbbbbbbbb", "Calzone", 1)], "Pizza Place"),
        _order(3, NOODLE_BAR, "delivered", 5.00, [("menu-ccccccccccccccc", "Ramen", 1)], "Noodle Bar"),
        _order(4, NOODLE_BAR, "placed", 50.00, [("menu-ccccccccccccccc", "Ramen", 3)], "Noodle Bar"),
        _order(5, PIZZA_PLACE, "cancelled", 99.00, [("menu-bbbbbbbbbbbbbbb", "Calzone", 9)], "Pizza Place"),
    ]))
    monkeypatch.setenv("ORDERS_DATA_PATH", str(path))
    return path


@pytest.fixture
def reports(orders_path):
    return ReportService(OrderRepository(orders_path))


def test_revenue_counts_only_delivered_orders(reports):
    rows = [row.model_dump() for row in reports.revenue_by_restaurant()]

    assert rows == [
        {"restaurant_id": PIZZA_PLACE, "restaurant_name": "Pizza Place", "revenue": 30.30},
        {"restaurant_id": NOODLE_BAR, "restaurant_name": "Noodle Bar", "revenue": 5.00},
    ]


def test_top_menu_items_skip_cancelled_orders(reports):
    rows = [(row.name, row.quantity) for row in reports.top_menu_items()]

    assert rows == [("Ramen", 4), ("Pizza", 2), ("Calzone", 1)]


def test_order_counts_group_every_saved_status(reports):
    rows = [(row.status, row.count) for row in reports.order_counts_by_status()]

    assert rows == [("delivered", 3), ("cancelled", 1), ("placed", 1)]


def test_order_counts_treat_legacy_confirmed_orders_as_accepted(tmp_path):
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([
        _order(1, PIZZA_PLACE, "confirmed", 10.00, [("menu-aaaaaaaaaaaaaaa", "Pizza", 1)]),
        _order(2, PIZZA_PLACE, "accepted", 10.00, [("menu-aaaaaaaaaaaaaaa", "Pizza", 1)]),
    ]))

    rows = ReportService(OrderRepository(path)).order_counts_by_status()

    assert [(row.status, row.count) for row in rows] == [("accepted", 2)]


def test_ties_sort_by_name_then_id(tmp_path):
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([
        _order(1, NOODLE_BAR, "delivered", 10.00, [("menu-bbbbbbbbbbbbbbb", "Soup", 1)], "Same Name"),
        _order(2, PIZZA_PLACE, "delivered", 10.00, [("menu-aaaaaaaaaaaaaaa", "Soup", 1)], "Same Name"),
        _order(3, PIZZA_PLACE, "placed", 10.00, [("menu-ccccccccccccccc", "Bread", 1)]),
    ]))
    reports = ReportService(OrderRepository(path))

    assert [row.restaurant_id for row in reports.revenue_by_restaurant()] == [PIZZA_PLACE, NOODLE_BAR]
    assert [row.item_id for row in reports.top_menu_items()] == [
        "menu-ccccccccccccccc", "menu-aaaaaaaaaaaaaaa", "menu-bbbbbbbbbbbbbbb",
    ]


def test_orders_saved_without_a_restaurant_name_still_report(tmp_path):
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([_order(1, PIZZA_PLACE, "delivered", 12.00, [("menu-aaaaaaaaaaaaaaa", "Pizza", 1)])]))

    [row] = ReportService(OrderRepository(path)).revenue_by_restaurant()

    assert (row.restaurant_id, row.restaurant_name, row.revenue) == (PIZZA_PLACE, None, 12.00)


def test_reports_are_empty_without_orders(tmp_path):
    reports = ReportService(OrderRepository(tmp_path / "missing.json"))

    assert reports.revenue_by_restaurant() == []
    assert reports.top_menu_items() == []
    assert reports.order_counts_by_status() == []


def test_reports_never_change_the_order_file(orders_path, reports):
    before = orders_path.read_bytes()
    reports.revenue_by_restaurant()
    reports.top_menu_items()
    reports.order_counts_by_status()

    assert orders_path.read_bytes() == before


REPORT_PATHS = ["/reports/revenue-by-restaurant", "/reports/top-menu-items", "/reports/order-counts"]


@pytest.mark.parametrize("path", REPORT_PATHS)
def test_admin_can_read_each_report(orders_path, auth_headers, path):
    response = TestClient(app).get(path, headers=auth_headers("pakd.admin@example.com"))

    assert response.status_code == 200
    assert len(response.json()) > 0


@pytest.mark.parametrize("path", REPORT_PATHS)
@pytest.mark.parametrize(("email", "status"), [
    (None, 401),
    ("liam.vance.kelowna@gmail.com", 403),
    ("noah.lindqvist.yeg@gmail.com", 403),
])
def test_reports_are_admin_only(orders_path, auth_headers, path, email, status):
    headers = auth_headers(email) if email else {}

    assert TestClient(app).get(path, headers=headers).status_code == status


def test_reports_page_is_served():
    page = TestClient(app).get("/app/reports.html")

    assert page.status_code == 200
    assert "./js/reports.js" in page.text
