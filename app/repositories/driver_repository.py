import json
from pathlib import Path

class DriverRepository:
    def __init__(self, path : Path):
            self.path = path

    def _read_drivers(self) -> list[dict]:
        if not self.path.exists():
            return []
        
        with self.path.open("r") as file:
            return json.load(file)

    def get_all(self) -> list[dict]:
        return self._read_drivers()

    def get_by_id(self, driver_id : str) -> dict | None:
        return next((driver for driver in self. _read_drivers() if driver["id"] == driver_id) , None)