import json

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_drivers_as_restaurant_manager(
    auth_headers, users_path, tmp_path, monkeypatch
):
    drivers_path = tmp_path / "drivers.json"

    drivers = [
        {"id": "driver-123456789abcdef", "name": "John"},
        {"id": "driver-abcdef123456789", "name": "Jane"}
    ]

    with open(drivers_path, "w") as file:
        json.dump(drivers, file)

    monkeypatch.setenv("DRIVER_DATA_PATH", str(drivers_path))

    headers = auth_headers("noah.lindqvist.yeg@gmail.com")

    response = client.get("/drivers", headers=headers)

    assert response.status_code == 200
    assert response.json() == drivers


def test_get_drivers_as_customer(auth_headers, users_path):
    headers = auth_headers("liam.vance.kelowna@gmail.com")

    response = client.get("/drivers", headers=headers)

    assert response.status_code == 403


def test_get_drivers_unauthenticated():
    response = client.get("/drivers")

    assert response.status_code == 401