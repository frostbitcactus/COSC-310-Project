from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)

def test_get_restaurants():
    response = client.get("/restaurants")
    restaurants = response.json()

    assert response.status_code == 200
    assert isinstance(restaurants, list)
    assert len(restaurants) > 0
    assert "id" in restaurants[0]
    assert "name" in restaurants[0]

 
def test_get_restaurant():
    response = client.get("/restaurants/rest-002")
    restaurant = response.json()

    assert response.status_code == 200

    assert "id" in restaurant
    assert "name" in restaurant

def test_get_health():
    response = client.get("/health")
    
    assert response.status_code == 200
    
def test_get_restaurant_not_found():
    response = client.get("/restaurants/rest-999")

    assert response.status_code == 404


