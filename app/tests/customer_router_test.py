import pytest

from fastapi.testclient import TestClient
from app import main

@pytest.fixture
def client(customers_path, monkeypatch):
    monkeypatch.setenv("CUSTOMER_DATA_PATH", str(customers_path))
    return TestClient(main.app)

@pytest.fixture
def authentication_header():
    return {"Current-User-Email": "liam.vance.kelowna@gmail.com"}

def test_get_customer(client, authentication_header):
    response = client.get("/customers/liam.vance.kelowna@gmail.com", headers=authentication_header)

    assert response.status_code == 200
    assert response.json()["full_name"] == "Liam Vance"

def test_get_customer_unauthorized(client):
    response = client.get("/customers/liam.vance.kelowna@gmail.com")

    assert response.status_code == 401

def test_get_customer_forbidden(client):
    response = client.get("/customers/chloe.macleod.yyc@gmail.com", headers={"Current-User-Email": "liam.vance.kelowna@gmail.com"})

    assert response.status_code == 403

def test_update_customer(client, authentication_header):
    response = client.patch("/customers/liam.vance.kelowna@gmail.com", headers=authentication_header, json={"full_name": "Liam Smith"})

    assert response.status_code == 200
    assert response.json()["full_name"] == "Liam Smith"
    assert response.json()["phone_number"] == "250-555-0148"

def test_update_customer_invalid_data(client, authentication_header):
    response = client.patch("/customers/liam.vance.kelowna@gmail.com", headers=authentication_header, json={"phone_number": "123"})

    assert response.status_code == 422

def test_update_customer_forbidden(client):
    response = client.patch("/customers/chloe.macleod.yyc@gmail.com", headers={"Current-User-Email": "liam.vance.kelowna@gmail.com"}, json={"full_name": "Changed Name"})

    assert response.status_code == 403

def test_deactivate_customer(client, authentication_header):
    response = client.post("/customers/liam.vance.kelowna@gmail.com/deactivate", headers=authentication_header)

    assert response.status_code == 200
    assert response.json()["active"] is False

def test_deactivate_customer_forbidden(client):
    response = client.post("/customers/chloe.macleod.yyc@gmail.com/deactivate", headers={"Current-User-Email": "liam.vance.kelowna@gmail.com"})

    assert response.status_code == 403
