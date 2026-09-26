import json

from app.repositories.restaurant_repository import RestaurantRepository


def test_get_all(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text(json.dumps([
        {
            "id": "rest-002",
            "name": "Chipotle",
            "cuisine": "Mexican",
            "address": "Kelowna, BC",
        }
    ]))

    repository = RestaurantRepository(str(test_json))
    restaurants = repository.get_all()

    assert len(restaurants) == 1
    assert restaurants[0].id == "rest-002"


def test_get_all_empty_file(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text("[]")

    repository = RestaurantRepository(str(test_json))

    assert repository.get_all() == []


def test_get_by_id(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text(json.dumps([
        {
            "id": "rest-002",
            "name": "Chipotle",
            "cuisine": "Mexican",
            "address": "Kelowna, BC",
        }
    ]))

    repository = RestaurantRepository(str(test_json))
    restaurant = repository.get_by_id("rest-002")

    assert restaurant is not None
    assert restaurant.id == "rest-002"


def test_get_by_id_missing(tmp_path):
    test_json = tmp_path / "restaurants.json"
    test_json.write_text("[]")

    repository = RestaurantRepository(str(test_json))

    assert repository.get_by_id("missing-id") is None
