from fastapi.testclient import TestClient

from app.main import app
from app.schemas.menu_item import MenuItemReading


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

def test_menu_page_loads_with_required_elements():

    response = client.get("/app/menu.html")

    assert response.status_code == 200
    for element_id in ["back-link", "menu-title", "menu-status", "menu-list"]:
        assert f'id="{element_id}"' in response.text
    assert './js/menu.js' in response.text


def test_mock_menu_items_match_reading_schema_and_mock_restaurants():

    mock_items = client.get("/app/mocks/menu_items.json").json()
    mock_restaurant_ids = {
        restaurant["id"]
        for restaurant in client.get("/app/mocks/restaurants.json").json()
    }

    items = [MenuItemReading(**item) for item in mock_items]

    assert {item.restaurant_id for item in items} <= mock_restaurant_ids
    assert any(not item.available for item in items)
    for item in items:
        assert item.discounted_price == round(item.original_price * (1 - item.discount_fraction), 2)
        assert item.is_discounted == (item.discount_fraction > 0)


def test_menu_item_page_loads_with_required_elements():

    response = client.get("/app/menu-item.html")

    assert response.status_code == 200
    for element_id in ["back-link", "item-status", "item-details", "item-name", "item-price", "item-availability"]:
        assert f'id="{element_id}"' in response.text
    assert './js/menu-item.js' in response.text

def test_customer_profile_page_loads_with_required_elements():
    response = client.get("/app/customer-profile.html")

    assert response.status_code == 200

    for element_id in [
        "customer-profile-form",
        "email",
        "full-name",
        "phone-number",
        "address",
        "update-profile-button",
        "message-response"
    ]:
        assert f'id="{element_id}"' in response.text

    assert "Customer Profile" in response.text