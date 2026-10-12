from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_restaurant_page_loads():

    response = client.get("/app/create_restaurant_form.html")

    assert response.status_code == 200
    assert "Restaurant Information" in response.text
    assert "Create Restaurant" in response.text

    