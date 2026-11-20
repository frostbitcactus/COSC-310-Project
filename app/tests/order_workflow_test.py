from app.repositories.order_repository import OrderRepository
from app.tests.order_flow_fixtures import order_flow


def test_real_registration_menu_cart_checkout_and_order_reload(order_flow):
    f = order_flow
    menu = f["client"].get(f"/restaurants/{f['cart'].restaurant_id}/menu")
    assert menu.status_code == 200
    assert f["cart"].items[0].menu_item_id == menu.json()[0]["id"]
    response = f["client"].post("/checkout", headers=f["headers"], json={"total_price": 0.01})
    assert response.status_code == 201, response.text
    order = response.json()
    assert order["customer_id"] == f["email"]
    assert order["total_price"] == "32.00"  # 25.90 food + 3.11 tax + 2.99 delivery.
    assert f["carts"].get_active(f["email"]) is None
    reopened = OrderRepository(f["paths"]["orders"])
    assert reopened.get_by_id(order["order_id"])["order_id"] == order["order_id"]
    result = f["client"].get(f"/orders/{order['order_id']}", headers=f["headers"])
    assert result.status_code == 200
    assert result.json() == order
    history = f["client"].get("/orders", headers=f["headers"]).json()
    assert history == [order]

