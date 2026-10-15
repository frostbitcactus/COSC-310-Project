import json

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def setup_restaurant_data(tmp_path, monkeypatch, restaurants):
    test_json = tmp_path / "restaurants.json"

    test_json.write_text(json.dumps(restaurants))

    monkeypatch.setenv(
        "RESTAURANTS_DATA_PATH",
        str(test_json)
    )


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_restaurant_listing_uses_isolated_data(tmp_path, monkeypatch):
    restaurants = [
        {
            "id": "rest-69dccb8159c94eb",
            "name": "Test Pizza",
            "cuisine": "Italian",
            "rating": 4.5,
            "review_count": 100,
            "delivery_time_min": 20,
            "delivery_time_max": 30,
            "delivery_fee": 2.99,
            "order_min_allowed_to_deliver": 15,
            "address": "123 Test Street",
            "menu_categories": ["Pizza", "Drinks"]
        },
        {
            "id": "rest-12512ce6e8ed402",
            "name": "Test Sushi",
            "cuisine": "Japanese",
            "rating": 4.2,
            "review_count": 75,
            "delivery_time_min": 25,
            "delivery_time_max": 40,
            "delivery_fee": 3.99,
            "order_min_allowed_to_deliver": 20,
            "address": "456 Test Avenue",
            "menu_categories": ["Sushi", "Drinks"]
        }
    ]

    setup_restaurant_data(
        tmp_path,
        monkeypatch,
        restaurants
    )

    response = client.get("/restaurants")

    assert response.status_code == 200

    result = response.json()

    assert len(result) == 2
    assert result[0]["name"] == "Test Pizza"
    assert result[1]["name"] == "Test Sushi"


def test_restaurant_listing_empty_data(tmp_path, monkeypatch):
    setup_restaurant_data(
        tmp_path,
        monkeypatch,
        []
    )

    response = client.get("/restaurants")

    assert response.status_code == 200
    assert response.json() == []