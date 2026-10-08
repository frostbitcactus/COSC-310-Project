import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

from app.schemas.menu_item import MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating


class MenuItemWriteRepository:
    # Share one lock across writer instances in this application process.
    _write_lock = Lock()

    def __init__(self, path):
        self.path = Path(path)

    def _read_items(self) -> list[dict]:
        if not self.path.exists():
            return []

        with self.path.open(encoding="utf-8") as file:
            items = json.load(file)

        if not isinstance(items, list):
            raise ValueError("Menu data must be a JSON list")

        seen_ids = set()
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Each menu item must be a JSON object")
            item_id = item.get("id")
            restaurant_id = item.get("restaurant_id")
            if not isinstance(item_id, str) or not item_id.strip():
                raise ValueError("Stored menu items need a string ID")
            if not isinstance(restaurant_id, str) or not restaurant_id.strip():
                raise ValueError("Stored menu items need a restaurant ID")
            if item_id in seen_ids:
                raise ValueError("Stored menu item IDs must be unique")
            seen_ids.add(item_id)
            fields = {key: value for key, value in item.items() if key not in ("id", "restaurant_id")}
            MenuItemWriting(**fields)
        return items

    def _save_items(self, items: list[dict]) -> None:
        # Finish writing a separate file before replacing the stored data.
        temporary_path = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                    suffix=".tmp", delete=False) as file:
                temporary_path = Path(file.name)
                json.dump(items, file, indent=2)
                file.write("\n")
            temporary_path.replace(self.path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def create_menu_item(self, data: MenuItemWriting, restaurant_id: str,
                         menu_item_id: str) -> dict:
        # The service supplies both IDs and checks the restaurant/category.
        if not restaurant_id.strip() or not menu_item_id.strip():
            raise ValueError("Restaurant and menu item IDs cannot be empty")

        with self._write_lock:
            items = self._read_items()
            if any(item["id"] == menu_item_id for item in items):
                raise ValueError("Menu item ID already exists")
            new_item = {
                "id": menu_item_id,
                "restaurant_id": restaurant_id,
                **data.model_dump(mode="json"),
            }
            items.append(new_item)
            self._save_items(items)
            return new_item

    def update_menu_item(self, data: MenuItemUpdating, menu_item_id: str,
                         restaurant_id: str) -> dict | None:
        with self._write_lock:
            items = self._read_items()
            for item in items:
                if item["id"] == menu_item_id and item["restaurant_id"] == restaurant_id:
                    changes = data.model_dump(mode="json", exclude_unset=True)
                    if changes:
                        item.update(changes)
                        self._save_items(items)
                    return item
            return None
