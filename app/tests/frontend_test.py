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


def test_search_and_cuisine_controls_exist():
    response = client.get("/app/")

    assert response.status_code == 200
    assert 'id="search-input"' in response.text
    assert 'id="cuisine-filters"' in response.text


def test_loading_message_exists():
    response = client.get("/app/")

    assert response.status_code == 200
    assert "Loading restaurants" in response.text


def test_no_results_message_exists():
    response = client.get("/app/js/restaurants.js")

    assert response.status_code == 200
    assert "No restaurants found" in response.text
    assert "Try a different name or cuisine." in response.text


def test_error_message_exists():
    response = client.get("/app/js/restaurants.js")

    assert response.status_code == 200
    assert "Could not load restaurants." in response.text


def test_search_and_filter_functions_exist():
    response = client.get("/app/js/restaurants.js")

    assert response.status_code == 200
    assert "function filterRestaurants()" in response.text
    assert "function createCuisineFilters()" in response.text
