import json
from pathlib import Path

from app.schemas.menu_item import MenuItem


class MenuItemReadRepository:
    def __init__(self, path: Path):
        self.path = Path(path)

    def get_all(self, restaurant_id: str) -> list[MenuItem]:
        return [
            MenuItem(**record)
            for record in self._load_records()
            if record.get("restaurant_id") == restaurant_id
        ]

    def get_by_id(self, menu_item_id: str, restaurant_id: str) -> MenuItem | None:
        for record in self._load_records():
            if record.get("id") == menu_item_id and record.get("restaurant_id") == restaurant_id:
                return MenuItem(**record)

        return None

    def _load_records(self) -> list[dict]:
        if not self.path.exists():
            return []

        with open(self.path, "r") as file:
            return json.load(file)
