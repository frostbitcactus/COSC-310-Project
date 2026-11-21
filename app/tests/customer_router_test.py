import json

import pytest
from fastapi.testclient import TestClient

from app import main

CUSTOMER_EMAIL = "liam.vance.kelowna@gmail.com"
MANAGER_EMAIL = "noah.lindqvist.yeg@gmail.com"


@pytest.fixture
def client(users_path):
    return TestClient(main.app)


@pytest.fixture
def authentication_header(auth_headers):
    return auth_headers(CUSTOMER_EMAIL)


def test_get_customer(client, authentication_header):
    response = client.get("/customers/me", headers=authentication_header)

    assert response.status_code == 200
    assert response.json()["full_name"] == "Liam Vance"
    assert "password_hash" not in response.json()

def test_get_customer_unauthorized(client):
    response = client.get("/customers/me")

    assert response.status_code == 401

def test_get_customer_forbidden_for_restaurant_manager(client, auth_headers):
    response = client.get("/customers/me", headers=auth_headers(MANAGER_EMAIL))

    assert response.status_code == 403

def test_update_customer(client, authentication_header, users_path):
    response = client.patch("/customers/me", headers=authentication_header, json={"full_name": "Liam Smith"})

    assert response.status_code == 200
    assert response.json()["full_name"] == "Liam Smith"
    assert response.json()["phone_number"] == "250-555-0148"
    stored = next(user for user in json.loads(users_path.read_text()) if user["email"] == CUSTOMER_EMAIL)
    assert stored["full_name"] == "Liam Smith"

def test_update_customer_invalid_data(client, authentication_header):
    response = client.patch("/customers/me", headers=authentication_header, json={"phone_number": "123"})

    assert response.status_code == 422

@pytest.mark.parametrize("changes", [{"full_name": None}, {"address": None}, {"full_name": ""}])
def test_update_customer_rejects_null_or_empty_fields_without_writing(client, authentication_header, users_path, changes):
    before = users_path.read_bytes()

    response = client.patch("/customers/me", headers=authentication_header, json=changes)

    assert response.status_code == 422
    assert users_path.read_bytes() == before

def test_update_customer_unauthorized(client):
    response = client.patch("/customers/me", json={"full_name": "Changed Name"})

    assert response.status_code == 401

def test_deactivate_customer(client, authentication_header):
    response = client.post("/customers/me/deactivate", headers=authentication_header)

    assert response.status_code == 200
    assert response.json()["active"] is False

def test_deactivate_customer_forbidden_for_restaurant_manager(client, auth_headers):
    response = client.post("/customers/me/deactivate", headers=auth_headers(MANAGER_EMAIL))

    assert response.status_code == 403

def test_update_customer_address(client, authentication_header):
    response = client.patch("/customers/me", headers=authentication_header, json={"address": "123 New Street, Vancouver, BC"})

    assert response.status_code == 200
    assert response.json()["address"] == "123 New Street, Vancouver, BC"

@pytest.mark.parametrize("changes", [{"role": "admin"}, {"email": "new.email@example.com"}, {"active": True}])
def test_update_customer_protected_field_should_not_be_changed(client, authentication_header, changes):
    response = client.patch("/customers/me", headers=authentication_header, json=changes)

    assert response.status_code == 422

def test_update_customer_removed_authenticated_customer_should_not_update_unauthorized(client, authentication_header, users_path):
    users = [user for user in json.loads(users_path.read_text()) if user["email"] != CUSTOMER_EMAIL]
    users_path.write_text(json.dumps(users))

    response = client.patch("/customers/me", headers=authentication_header, json={"full_name": "New Name"})

    assert response.status_code == 401

def test_update_deactivated_customer_unauthorized(client, authentication_header):
    deactivate_response = client.post("/customers/me/deactivate", headers=authentication_header)

    assert deactivate_response.status_code == 200

    update_response = client.patch("/customers/me", headers=authentication_header, json={"full_name": "Updated Name"})

    assert update_response.status_code == 401
