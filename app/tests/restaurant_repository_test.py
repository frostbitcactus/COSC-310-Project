from pathlib import Path
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import Restaurant
from app.core.config import get_restaurants_path


restaurant_data : RestaurantRepository = RestaurantRepository(get_restaurants_path())

def test_get_all(tmp_path):
    test_json : Path = tmp_path / "restaurants.json"
    test_json.write_text("[]")

    repository : RestaurantRepository = RestaurantRepository(str(test_json))
    restaurants : list [Restaurant]= repository.get_all()

    assert restaurants == []
    assert len(restaurants) == 0

def test_failure_get_all(tmp_path):
    test_json : Path = tmp_path / "restaurants.json"
    test_json.write_text("[\"Invalid Json \"]")

    repository : RestaurantRepository = RestaurantRepository(str(test_json))
    restaurants : list [Restaurant]= repository.get_all()

    assert restaurants == []
    assert len(restaurants) == 0



def test_get_by_id():
    restaurant : Restaurant | None =  restaurant_data.get_by_id("rest-002")

    assert restaurant is not None
    assert restaurant.id == "rest-002"
