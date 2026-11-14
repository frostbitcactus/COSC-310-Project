import pytest, json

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

def test_update_customer_address(client, authentication_header):
    response = client.patch("/customers/liam.vance.kelowna@gmail.com", headers=authentication_header, json={"address": "123 New Street, Vancouver, BC"})

    assert response.status_code == 200
    assert response.json()["address"] == "123 New Street, Vancouver, BC"

def test_update_customer_protected_field_should_be_changed(client, authentication_header):
    response = client.patch("/customers/liam.vance.kelowna@gmail.com", headers=authentication_header,json={"role": "admin"})

    assert response.status_code == 422

def test_update_customer_removed_authenticated_customer_should_not_update_unauthorized(client, authentication_header, customers_path):
    with open(customers_path, "r") as file:
        customers = json.load(file)

    customers = [customer for customer in customers if customer["email"] != "liam.vance.kelowna@gmail.com"]

    with open(customers_path, "w") as file:
        json.dump(customers, file)

    response = client.patch( "/customers/liam.vance.kelowna@gmail.com", headers=authentication_header, json={"full_name": "New Name"})

    assert response.status_code == 401

def test_update_deactivated_customer_unauthorized(client, authentication_header):
    email : str = "liam.vance.kelowna@gmail.com"

    deactivate_response = client.post(f"/customers/{email}/deactivate", headers=authentication_header)

    assert deactivate_response.status_code == 200

    update_response = client.patch(f"/customers/{email}",headers=authentication_header, json={"full_name": "Updated Name"})

    assert update_response.status_code == 401
    assert update_response.json()["detail"] == "Account is inactive."