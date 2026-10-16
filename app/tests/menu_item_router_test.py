from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def client(menu_path, restaurants_path, monkeypatch):
    monkeypatch.setenv("MENU_ITEMS_DATA_PATH", str(menu_path))
    monkeypatch.setenv("RESTAURANTS_DATA_PATH", str(restaurants_path))
    return TestClient(main.app)


def test_get_menu_returns_items_with_calculated_fields(client):
    response = client.get("/restaurants/rest-69dccb8159c94eb/menu")

    assert response.status_code == 200
    menu = response.json()
    assert [item["id"] for item in menu] == ["menu-8bad2fa32f89415"]
    assert menu[0]["restaurant_id"] == "rest-69dccb8159c94eb"
    assert menu[0]["discounted_price"] == 12.95
    assert menu[0]["is_discounted"] is True
    assert Path(menu[0]["picture_path"]) == Path("images/placeholder.png")


def test_get_menu_excludes_other_restaurants_items(client):
    menu = client.get("/restaurants/rest-12512ce6e8ed402/menu").json()

    assert {item["restaurant_id"] for item in menu} == {"rest-12512ce6e8ed402"}
    assert "menu-8bad2fa32f89415" not in [item["id"] for item in menu]


def test_get_menu_returns_empty_list_for_restaurant_without_items(client, empty_menu_restaurant_id):
    response = client.get(f"/restaurants/{empty_menu_restaurant_id}/menu")

    assert response.status_code == 200
    assert response.json() == []


def test_get_menu_returns_404_for_unknown_restaurant(client):
    response = client.get("/restaurants/rest-ffffffffffffff0/menu")

    assert response.status_code == 404
    assert response.json() == {"detail": "Restaurant not found"}


def test_get_menu_returns_404_for_malformed_restaurant_id(client):
    response = client.get("/restaurants/not-a-real-id/menu")

    assert response.status_code == 404


def test_get_menu_is_documented_with_response_model_and_404(client):
    operation = client.get("/openapi.json").json()["paths"]["/restaurants/{restaurant_id}/menu"]["get"]

    assert operation["summary"] == "Get a restaurant's menu"
    assert "404" in operation["responses"]
    assert operation["parameters"][0]["description"]
    schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
    assert schema["items"]["$ref"].endswith("/MenuItemReading")


def test_get_menu_item_returns_item_with_calculated_fields(client):
    response = client.get("/restaurants/rest-69dccb8159c94eb/menu/menu-8bad2fa32f89415")

    assert response.status_code == 200
    item = response.json()
    assert item["id"] == "menu-8bad2fa32f89415"
    assert item["restaurant_id"] == "rest-69dccb8159c94eb"
    assert item["name"] == "Margherita Pizza"
    assert item["discounted_price"] == 12.95
    assert item["available"] is True


def test_get_menu_item_returns_404_for_unknown_restaurant(client):
    response = client.get("/restaurants/rest-ffffffffffffff0/menu/menu-8bad2fa32f89415")

    assert response.status_code == 404
    assert response.json() == {"detail": "Restaurant not found"}


def test_get_menu_item_returns_404_for_missing_item(client):
    response = client.get("/restaurants/rest-69dccb8159c94eb/menu/menu-ffffffffffffff0")

    assert response.status_code == 404
    assert response.json() == {"detail": "Menu item not found"}


def test_get_menu_item_returns_404_for_item_from_another_restaurant(client):
    response = client.get("/restaurants/rest-12512ce6e8ed402/menu/menu-8bad2fa32f89415")

    assert response.status_code == 404
    assert response.json() == {"detail": "Menu item not found"}


def test_get_menu_item_is_documented_with_response_model_and_404(client):
    operation = client.get("/openapi.json").json()["paths"]["/restaurants/{restaurant_id}/menu/{item_id}"]["get"]

    assert operation["summary"] == "Get one menu item"
    assert "404" in operation["responses"]
    assert all(parameter["description"] for parameter in operation["parameters"])
    schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
    assert schema["$ref"].endswith("/MenuItemReading")
