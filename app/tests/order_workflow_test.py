import json

import pytest

from app.repositories.order_repository import OrderRepository
from app.tests.order_flow_fixtures import order_flow


def test_real_registration_menu_cart_checkout_and_order_reload(order_flow):
    f = order_flow
    # Start with an empty cart, then add through the real authenticated HTTP route.
    f["client"].delete("/cart", headers=f["headers"])
    added = f["client"].post("/cart/items", headers=f["headers"], json={
        "restaurant_id": f["cart"].restaurant_id,
        "menu_item_id": f["cart"].items[0].menu_item_id,
        "quantity": 2,
    })
    assert added.status_code == 201, added.text
    cart_response = f["client"].get("/cart", headers=f["headers"])
    assert cart_response.status_code == 200, cart_response.text
    assert cart_response.json()["total"] == "32.00"
    menu = f["client"].get(f"/restaurants/{f['cart'].restaurant_id}/menu")
    assert menu.status_code == 200
    assert f["cart"].items[0].menu_item_id == menu.json()[0]["id"]
    response = f["client"].post("/checkout", headers=f["headers"], json={"total_price": 0.01})
    assert response.status_code == 201, response.text
    order = response.json()
    assert order["customer_id"] == f["email"]
    assert order["total_price"] == 32.00  # 25.90 food + 3.11 tax + 2.99 delivery.
    assert f["carts"].get_active(f["email"]) is None
    reopened = OrderRepository(f["paths"]["orders"])
    assert reopened.get_by_id(order["order_id"])["order_id"] == order["order_id"]
    result = f["client"].get(f"/orders/{order['order_id']}", headers=f["headers"])
    assert result.status_code == 200
    assert result.json() == order
    history = f["client"].get("/orders", headers=f["headers"]).json()
    assert history == [order]



def test_profile_address_changes_preserve_each_saved_order(order_flow):
    f = order_flow
    client, headers = f["client"], f["headers"]
    profile = client.get("/customers/me", headers=headers)
    assert profile.status_code == 200
    first_address = profile.json()["address"]
    assert client.delete("/cart", headers=headers).status_code == 200
    orders = []
    for address in [first_address, "2 New Street"]:
        updated = client.patch("/customers/me", headers=headers, json={"address": address})
        assert updated.status_code == 200
        added = client.post("/cart/items", headers=headers, json={
            "restaurant_id": f["cart"].restaurant_id,
            "menu_item_id": f["cart"].items[0].menu_item_id,
            "quantity": 2,
        })
        assert added.status_code == 201, added.text
        response = client.post("/checkout", headers=headers)
        assert response.status_code == 201, response.text
        assert response.json()["delivery_address"] == address
        orders.append(response.json())
    reopened = OrderRepository(f["paths"]["orders"])
    before = f["paths"]["orders"].read_bytes()
    for order, address in zip(orders, [first_address, "2 New Street"]):
        assert reopened.get_by_id(order["order_id"])["delivery_address"] == address
        detail = client.get(f"/orders/{order['order_id']}", headers=headers)
        assert detail.status_code == 200
        assert detail.json() == order
    history = client.get("/orders", headers=headers)
    assert history.status_code == 200
    assert history.json() == list(reversed(orders))
    assert f["paths"]["orders"].read_bytes() == before


def test_cart_page_links_to_checkout_and_history(order_flow):
    client = order_flow["client"]
    page = client.get("/app/cart.html")
    assert page.status_code == 200
    assert 'href="./checkout.html"' in page.text
    assert 'href="./order-history.html"' in page.text
    assert client.get("/app/checkout.html").status_code == 200
    assert client.get("/app/order-confirmation.html").status_code == 200
    assert client.get("/app/order-history.html").status_code == 200


def _update_first_record(path, **changes):
    records = json.loads(path.read_text())
    records[0].update(changes)
    path.write_text(json.dumps(records))


def _add_two_pizzas_through_the_api(f):
    f["client"].delete("/cart", headers=f["headers"])
    added = f["client"].post("/cart/items", headers=f["headers"], json={
        "restaurant_id": f["cart"].restaurant_id,
        "menu_item_id": f["cart"].items[0].menu_item_id,
        "quantity": 2,
    })
    assert added.status_code == 201, added.text


@pytest.mark.parametrize(("data_file", "changes"), [
    ("menu_items", {"original_price": 99.0, "discount_fraction": 0}),
    ("menu_items", {"available": False}),
    ("restaurants", {"name": "Renamed Pizza Place"}),
])
def test_later_menu_and_restaurant_changes_do_not_rewrite_a_saved_order(order_flow, data_file, changes):
    f = order_flow
    order = f["client"].post("/checkout", headers=f["headers"]).json()
    assert order["restaurant_name"] == "Mama Rosa's Pizza"

    _update_first_record(f["paths"][data_file], **changes)

    detail = f["client"].get(f"/orders/{order['order_id']}", headers=f["headers"])
    assert detail.status_code == 200
    assert detail.json() == order
    assert f["client"].get("/orders", headers=f["headers"]).json() == [order]
    assert order["items"][0]["name"] == "Margherita Pizza"
    assert order["items"][0]["unit_price"] == 12.95


def test_item_made_unavailable_before_checkout_is_rejected_without_an_order(order_flow):
    f = order_flow
    _add_two_pizzas_through_the_api(f)
    cart_before = f["client"].get("/cart", headers=f["headers"]).json()

    _update_first_record(f["paths"]["menu_items"], available=False)

    response = f["client"].post("/checkout", headers=f["headers"])
    assert response.status_code == 400
    assert f["orders"].load_orders() == []
    cart_after = f["client"].get("/cart", headers=f["headers"]).json()
    assert cart_after["cart_id"] == cart_before["cart_id"]
    assert [(line["item_id"], line["quantity"]) for line in cart_after["items"]] == [
        (line["item_id"], line["quantity"]) for line in cart_before["items"]
    ]


def test_price_change_before_checkout_is_used_by_the_cart_and_the_order(order_flow):
    f = order_flow
    _add_two_pizzas_through_the_api(f)
    assert f["client"].get("/cart", headers=f["headers"]).json()["total"] == "32.00"

    _update_first_record(f["paths"]["menu_items"], original_price=20.0, discount_fraction=0)

    cart = f["client"].get("/cart", headers=f["headers"]).json()
    assert cart["items"][0]["effective_price"] == "20.00"
    assert cart["total"] == "47.79"
    order = f["client"].post("/checkout", headers=f["headers"]).json()
    assert order["items"][0]["unit_price"] == 20.00
    assert order["total_price"] == 47.79
