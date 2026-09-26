from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)

def test_get_restaurants():
    response = client.get("/restaurant")

    restaurants = response.json()
    assert response.status_code == 200
    assert len(restaurants) > 0

    print(restaurants)
    assert "id" in restaurants[0]
    assert "name" in restaurants[0]

 
def test_get_restaurant():
    response = client.get("/restaurant/rest-002")
    restaurant = response.json()

    assert response.status_code == 200

    assert "id" in restaurant
    assert "name" in restaurant



