import json

from fastapi.testclient import TestClient

from app.main import app
from app.tests.test_cart_router import configure_cart_data

client = TestClient(app)
EMAIL = "liam.vance.kelowna@gmail.com"
ITEM = {"restaurant_id": "rest-69dccb8159c94eb", "menu_item_id": "menu-8bad2fa32f89415"}


def test_cart_reads_price_changes_and_unavailability_from_storage(
    monkeypatch, tmp_path, users_path, auth_headers
):
    configure_cart_data(monkeypatch, tmp_path)
    headers = auth_headers(EMAIL)
    assert client.post("/cart/items", json={**ITEM, "quantity": 3}, headers=headers).status_code == 201
    path = tmp_path / "menu_items.json"
    records = json.loads(path.read_text())
    records[0].update(original_price=10.05, discount_fraction=0.5, available=False)
    path.write_text(json.dumps(records), encoding="utf-8")
    response = client.get("/cart", headers=headers)
    assert response.status_code == 200
    cart = response.json()
    assert cart["items"][0]["effective_price"] == "5.03"
    assert cart["items"][0]["line_total"] == "15.09"
    assert cart["items"][0]["available"] is False
    assert cart["subtotal"] == "15.09"
    assert cart["tax"] == "1.81"
    assert cart["delivery_fee"] == "3.00"
    assert cart["total"] == "19.90"


def test_menu_and_cart_share_currency_rounding(monkeypatch, tmp_path, users_path, auth_headers):
    configure_cart_data(monkeypatch, tmp_path)
    path = tmp_path / "menu_items.json"
    records = json.loads(path.read_text())
    records[0].update(original_price=5.35, discount_fraction=0.5)
    path.write_text(json.dumps(records), encoding="utf-8")
    menu = client.get(f"/restaurants/{ITEM['restaurant_id']}/menu/{ITEM['menu_item_id']}")
    cart = client.post("/cart/items", json=ITEM, headers=auth_headers(EMAIL))
    assert menu.status_code == 200
    assert cart.status_code == 201
    assert menu.json()["discounted_price"] == 2.68
    assert cart.json()["items"][0]["effective_price"] == "2.68"
