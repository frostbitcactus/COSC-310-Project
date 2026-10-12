import json
from pathlib import Path

from app.schemas.menu_item import MenuItem


class MenuItemReadRepository:
    def __init__(self, path: Path):
        self.path = Path(path)

    def get_all(self, restaurant_id: str) -> list[MenuItem]:
        """Return the stored menu items that belong to one restaurant, in file order."""
        return [
            MenuItem(**record)
            for record in self._load_records()
            if record.get("restaurant_id") == restaurant_id
        ]

    def _load_records(self) -> list[dict]:
        # No menu file yet means no restaurant has menu items.
        if not self.path.exists():
            return []

        with open(self.path, "r") as file:
            return json.load(file)
