import json

import pytest
from fastapi.testclient import TestClient

from app.core.config import PROJECT_ROOT
from app.core.data_initialization import DATA_FILES, initialize_data
from app.main import app
from app.schemas.cart import CartStored
from app.schemas.delivery import DeliveryReading
from app.schemas.driver import DriverReading
from app.schemas.menu_item import MenuItem
from app.schemas.order import Order
from app.schemas.restaurant import RestaurantReading
from app.schemas.users import StoredUser

DEMO_DATA = PROJECT_ROOT / "docs" / "milestone3" / "demo-data"
if not DEMO_DATA.exists():
    DEMO_DATA = PROJECT_ROOT / "seed-data"
ACCOUNTS = [
    ("liam.vance.kelowna@gmail.com", "Cedar-Forest", "customer"),
    ("chloe.macleod.yyc@gmail.com", "Prairie-Chinook", "customer"),
    ("noah.lindqvist.yeg@gmail.com", "Maple-Harbour", "restaurant_manager"),
    ("maya.deschamps.bc@gmail.com", "Coastal-Rain", "restaurant_manager"),
    ("pakd.admin@example.com", "Summit-Admin", "admin"),
]


def _records(name):
    return json.loads((DEMO_DATA / (name + ".json")).read_text(encoding="utf-8"))


@pytest.fixture
def seeded_demo(tmp_path, monkeypatch):
    initialize_data(DEMO_DATA, tmp_path)
    for name, variable in [("users", "USERS"), ("restaurants", "RESTAURANTS"), ("menu_items", "MENU_ITEMS"),
                           ("carts", "CART"), ("orders", "ORDERS"), ("drivers", "DRIVER"), ("delivery", "DELIVERY")]:
        monkeypatch.setenv(variable + "_DATA_PATH", str(tmp_path / (name + ".json")))
    return TestClient(app), tmp_path


def _headers(client, email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": "Bearer " + response.json()["access_token"]}


@pytest.mark.parametrize("email, password, role", ACCOUNTS)
def test_demo_accounts_can_sign_in(seeded_demo, email, password, role):
    client, path = seeded_demo
    headers = _headers(client, email, password)
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["role"] == role
    assert "password" not in response.text
    if role == "restaurant_manager":
        assert response.json()["restaurant_id"] in {r["id"] for r in _records("restaurants")}


def test_demo_records_validate_and_all_relationships_are_consistent():
    for name, model in [("users", StoredUser), ("restaurants", RestaurantReading), ("menu_items", MenuItem),
                        ("carts", CartStored), ("orders", Order), ("drivers", DriverReading), ("delivery", DeliveryReading)]:
        for record in _records(name):
            model.model_validate(record)
    users = {u["email"]: u for u in _records("users")}
    restaurants = {r["id"]: r for r in _records("restaurants")}
    items = {i["id"]: i for i in _records("menu_items")}
    orders = {o["order_id"]: o for o in _records("orders")}
    carts = {c["id"]: c for c in _records("carts")}
    drivers = {d["id"] for d in _records("drivers")}
    assert len(users) == 5 and len(orders) == 6 and len(drivers) == 3
    managers = [u for u in users.values() if u["role"] == "restaurant_manager"]
    assert {u["restaurant_id"] for u in managers} == set(restaurants)
    for item in items.values():
        assert item["menu_category"] in restaurants[item["restaurant_id"]]["menu_categories"]
    for order in orders.values():
        restaurant = restaurants[order["restaurant_id"]]
        assert order["restaurant_name"] == restaurant["name"]
        assert order["delivery_address"] == users[order["customer_id"]]["address"]
        assert order["subtotal"] >= restaurant["order_min_allowed_to_deliver"]
        assert round(sum(i["quantity"] * i["unit_price"] for i in order["items"]), 2) == order["subtotal"]
        assert round(order["subtotal"] + order["tax"] + order["delivery_fee"], 2) == order["total_price"]
        cart = carts[order["cart_id"]]
        assert cart["customer_email"] == order["customer_id"] and cart["status"] == "closed"
        assert cart["restaurant_id"] == order["restaurant_id"]
        for item in order["items"]:
            assert items[item["item_id"]]["restaurant_id"] == order["restaurant_id"]
    active_orders = []
    for delivery in _records("delivery"):
        order = orders[delivery["order_id"]]
        if delivery["status"] == "delivered":
            assert order["order_status"] == "delivered" and delivery["driver_id"] in drivers
        else:
            assert delivery["status"] == "pending" and order["order_status"] == "ready_for_pickup"
            assert delivery["driver_id"] is None
            active_orders.append(delivery["order_id"])
    assert len(active_orders) == len(set(active_orders))


def test_demo_reports_match_the_documented_seed_totals(seeded_demo):
    client, path = seeded_demo
    headers = _headers(client, "pakd.admin@example.com", "Summit-Admin")
    revenue = client.get("/reports/revenue-by-restaurant", headers=headers)
    assert revenue.status_code == 200
    assert [(r["restaurant_name"], r["revenue"]) for r in revenue.json()] == [("Rosa's Pasta", 47.34), ("Mama Rosa's Pizza", 32.0)]
    items = client.get("/reports/top-menu-items", headers=headers)
    assert items.status_code == 200
    assert [(r["name"], r["quantity"]) for r in items.json()] == [("Tagliatelle Bolognese", 6), ("Margherita Pizza", 4)]
    counts = client.get("/reports/order-counts", headers=headers)
    assert counts.status_code == 200
    assert sum(r["count"] for r in counts.json()) == 6


def test_demo_ready_order_can_complete_with_its_manager(seeded_demo):
    client, path = seeded_demo
    headers = _headers(client, "maya.deschamps.bc@gmail.com", "Coastal-Rain")
    drivers = client.get("/drivers", headers=headers)
    assert drivers.status_code == 200
    delivery_id = "delivery-000000000000004"
    for action in ["assign/" + drivers.json()[0]["id"], "pickup", "complete"]:
        response = client.patch(f"/deliveries/{delivery_id}/{action}", headers=headers)
        assert response.status_code == 200, response.text
    orders = json.loads((path / "orders.json").read_text())
    assert next(o for o in orders if o["order_id"] == "order-000000000000004")["order_status"] == "delivered"


def test_demo_initialization_preserves_later_runtime_changes(seeded_demo):
    client, path = seeded_demo
    headers = _headers(client, "liam.vance.kelowna@gmail.com", "Cedar-Forest")
    assert client.patch("/customers/me", headers=headers, json={"address": "New runtime address"}).status_code == 200
    added = client.post("/cart/items", headers=headers, json={"restaurant_id": "rest-69dccb8159c94eb", "menu_item_id": "menu-8bad2fa32f89415", "quantity": 2})
    assert added.status_code == 201, added.text
    order = client.post("/checkout", headers=headers)
    assert order.status_code == 201, order.text
    before = {name: (path / name).read_bytes() for name in DATA_FILES}
    initialize_data(DEMO_DATA, path)
    assert {name: (path / name).read_bytes() for name in DATA_FILES} == before
