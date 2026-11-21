import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

from app.schemas.menu_item import MenuItem, MenuItemWriting
from app.schemas.menu_item_update import MenuItemUpdating


class DuplicateMenuItemIdError(ValueError):
    pass


class MenuItemRepository:
    _lock = Lock()

    def __init__(self, path):
        self.path = Path(path)

    def get_all(self, restaurant_id: str) -> list[MenuItem]:
        return [MenuItem(**record) for record in self._load() if record["restaurant_id"] == restaurant_id]

    def get_by_id(self, menu_item_id: str, restaurant_id: str) -> MenuItem | None:
        for record in self._load():
            if record["id"] == menu_item_id and record["restaurant_id"] == restaurant_id:
                return MenuItem(**record)
        return None

    def create_menu_item(self, data: MenuItemWriting, restaurant_id: str, menu_item_id: str) -> MenuItem:
        item = MenuItem(id=menu_item_id, restaurant_id=restaurant_id, **data.model_dump())
        with self._lock:
            records = self._load()
            if any(record["id"] == menu_item_id for record in records):
                raise DuplicateMenuItemIdError("Menu item ID already exists")
            records.append(item.model_dump(mode="json"))
            self._save(records)
        return item

    def update_menu_item(self, data: MenuItemUpdating, menu_item_id: str,
                         restaurant_id: str) -> MenuItem | None:
        with self._lock:
            records = self._load()
            for index, record in enumerate(records):
                if record["id"] == menu_item_id and record["restaurant_id"] == restaurant_id:
                    changes = data.model_dump(mode="json", exclude_unset=True)
                    if not changes:
                        return MenuItem(**record)
                    updated = MenuItem(**{**record, **changes})
                    records[index] = {**record, **updated.model_dump(mode="json")}
                    self._save(records)
                    return updated
            return None

    def _load(self) -> list[dict]:
        if not self.path.exists():
            return []

        with self.path.open(encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list):
            raise ValueError("Menu data must be a JSON list")

        seen_ids = set()
        for record in records:
            if not isinstance(record, dict):
                raise ValueError("Each menu item must be a JSON object")
            MenuItem(**record)
            if record["id"] in seen_ids:
                raise ValueError("Stored menu item IDs must be unique")
            seen_ids.add(record["id"])
        return records

    def _save(self, records: list[dict]) -> None:
        temporary_path = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                    suffix=".tmp", delete=False) as file:
                temporary_path = Path(file.name)
                json.dump(records, file, indent=2)
                file.write("\n")
            temporary_path.replace(self.path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
