import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from app.core.config import PROJECT_ROOT

DATA_FILES = ("users.json", "restaurants.json", "menu_items.json", "carts.json", "orders.json", "drivers.json", "delivery.json")


def initialize_data(seed_path: Path, data_path: Path) -> None:
    data_path.mkdir(parents=True, exist_ok=True)
    for name in DATA_FILES:
        destination = data_path / name
        if destination.exists():
            continue
        source = seed_path / name
        records = json.loads(source.read_text(encoding="utf-8")) if source.exists() else []
        if not isinstance(records, list):
            raise ValueError(f"{name} must contain a JSON list")
        temporary_path = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=data_path, delete=False) as file:
                temporary_path = Path(file.name)
                json.dump(records, file, indent=4, allow_nan=False)
            try:
                os.link(temporary_path, destination)
            except FileExistsError:
                pass
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    initialize_data(PROJECT_ROOT / "seed-data", PROJECT_ROOT / "data")
