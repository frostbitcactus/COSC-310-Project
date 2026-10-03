from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_frontend_page_loads():

    response = client.get("/app/")

    assert response.status_code == 200
    assert "PAKD Lunch" in response.text


def test_frontend_javascript_loads():

    response = client.get("/app/js/restaurants.js")

    assert response.status_code == 200