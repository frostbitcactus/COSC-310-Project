import json
from pathlib import Path
from app.schemas.restaurant_manager import RestaurantManagerReading

class RestaurantManagerRepository:
    def __init__(self, path) -> None:
        self.path = Path(path)

    def _get_restaurant_manager_records(self) -> list[dict]:
        if self.path.exists():
            with open(self.path, "r") as file:
                return json.load(file)

        return []

    def get_restaurant_manager(self, email: str) -> RestaurantManagerReading | None:
        for restaurant_manager in self._get_restaurant_manager_records():
            if restaurant_manager["email"].lower() == email.lower():
                return RestaurantManagerReading(**restaurant_manager)

        return None

    def assign_restaurant(self, email: str, restaurant_id: str) -> RestaurantManagerReading | None:

        restaurant_manager_records = self._get_restaurant_manager_records()

        for index, restaurant_manager in enumerate(restaurant_manager_records):
            if restaurant_manager["email"].lower() == email.lower():

                if restaurant_manager["restaurant_id"] is not None:
                    return None

                restaurant_manager["restaurant_id"] = restaurant_id
                restaurant_manager_records[index] = restaurant_manager

                with open(self.path, "w") as file:
                    json.dump(restaurant_manager_records, file, indent=4)

                return RestaurantManagerReading(**restaurant_manager)

        return None