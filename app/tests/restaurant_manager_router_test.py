import pytest

from fastapi.testclient import TestClient
from app import main

PATH : str = "/restaurant_manager/noah.lindqvist.yeg@gmail.com"

@pytest.fixture
def client(restaurant_managers_path, monkeypatch):
    monkeypatch.setenv("RESTAURANT_MANAGERS_DATA_PATH", str(restaurant_managers_path))
    return TestClient(main.app)

@pytest.fixture
def authentication_header():
    return {"Current-User-Email": "noah.lindqvist.yeg@gmail.com"}

def test_get_restaurant_manager(client, authentication_header):
    response = client.get(PATH, headers=authentication_header)

    assert response.status_code == 200
    assert response.json()["full_name"] == "Noah Lindqvist"

def test_get_restaurant_manager_unauthorized(client):
    response = client.get(PATH)

    assert response.status_code == 401

def test_get_restaurant_manager_forbidden(client):
    response = client.get(PATH, headers={"Current-User-Email": "maya.deschamps.bc@gmail.com"})

    assert response.status_code == 403