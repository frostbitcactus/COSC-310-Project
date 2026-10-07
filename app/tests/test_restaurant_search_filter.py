from types import SimpleNamespace

from app.services.restauraunt_service import RestaurantService


class FakeRestaurantRepository:
    def __init__(self):
        self.restaurants = [
            SimpleNamespace(
                id="rest-001",
                name="Mario's Pizza",
                cuisine="Italian"
            ),
            SimpleNamespace(
                id="rest-002",
                name="Burger Palace",
                cuisine="American"
            ),
            SimpleNamespace(
                id="rest-003",
                name="Pizza Garden",
                cuisine="Italian"
            ),
        ]

    def get_all(self):
        return self.restaurants


def test_search_restaurant_by_partial_name_case_insensitive():
    service = RestaurantService(FakeRestaurantRepository())

    restaurants = service.get_all_restaurants(name="PIZ")

    assert len(restaurants) == 2
    assert restaurants[0].name == "Mario's Pizza"
    assert restaurants[1].name == "Pizza Garden"


def test_filter_restaurants_by_cuisine():
    service = RestaurantService(FakeRestaurantRepository())

    restaurants = service.get_all_restaurants(cuisine="italian")

    assert len(restaurants) == 2
    assert restaurants[0].cuisine == "Italian"
    assert restaurants[1].cuisine == "Italian"


def test_search_name_and_cuisine_together():
    service = RestaurantService(FakeRestaurantRepository())

    restaurants = service.get_all_restaurants(
        name="mario",
        cuisine="Italian"
    )

    assert len(restaurants) == 1
    assert restaurants[0].name == "Mario's Pizza"


def test_no_matches_returns_empty_list():
    service = RestaurantService(FakeRestaurantRepository())

    restaurants = service.get_all_restaurants(
        name="sushi"
    )

    assert restaurants == []


def test_no_filters_returns_all_restaurants():
    service = RestaurantService(FakeRestaurantRepository())

    restaurants = service.get_all_restaurants()

    assert len(restaurants) == 3