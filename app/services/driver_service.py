from app.repositories.driver_repository import DriverRepository
from app.schemas.driver import DriverReading


class DriverNotFound(Exception):
    pass


class DriverService:
    def __init__(self, driver_repository: DriverRepository):
        self.driver_repository = driver_repository

    def get_all(self) -> list[DriverReading]:
        return self.driver_repository.get_all()

    def get_by_id(self, driver_id: str) -> DriverReading:
        driver = self.driver_repository.get_by_id(driver_id)

        if driver is None:
            raise DriverNotFound("Driver not found.")

        return driver