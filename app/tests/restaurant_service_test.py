from pathlib import Path

import pytest

from app.core.config import get_restaurants_path
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import Restaurant
from app.services.restauraunt_service import RestaurantService


restaurant_data = RestaurantRepository(get_restaurants_path())


def test_get_all_restaurants(tmp_path):
    test_json: Path = tmp_path / "restaurants.json"
    test_json.write_text("[]")

    repository = RestaurantRepository(str(test_json))
    restaurants: list[Restaurant] = RestaurantService(repository).get_all_restaurants()

    assert restaurants == []


def test_failure_get_all_restaurants(tmp_path):
    test_json: Path = tmp_path / "restaurants.json"
    test_json.write_text('["not a restaurant"]')

    repository = RestaurantRepository(str(test_json))

    with pytest.raises(TypeError):
        RestaurantService(repository).get_all_restaurants()


def test_get_restaurant_by_id():
    restaurant: Restaurant | None = RestaurantService(
        restaurant_data
    ).get_restaurant_by_id("rest-002")

    assert restaurant is not None
    assert restaurant.id == "rest-002"
