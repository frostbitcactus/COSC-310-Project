import json
from pathlib import Path
from app.schemas.driver import DriverReading

class DriverRepository:
    def __init__(self, path : Path):
            self.path = path

    def _read_drivers(self) -> list[DriverReading]:
        if not self.path.exists():
            return []
        
        with self.path.open("r") as file:
            drivers = json.load(file)

        return [DriverReading(**driver)for driver in drivers]

    def get_all(self) -> list[DriverReading]:
        return self._read_drivers()

    def get_by_id(self, driver_id : str) -> DriverReading | None:
        return next((driver for driver in self. _read_drivers() if driver.id == driver_id) , None)