import json, pytest
from app.schemas.driver import DriverReading
from app.repositories.driver_repository import DriverRepository

@pytest.fixture
def driver_repository(tmp_path):
    path = tmp_path / "drivers.json"
    path.write_text(json.dumps([{"id": "driver-123456789abcdef", "name": "John Smith"}]))

    return DriverRepository(path)

def test_get_all(driver_repository):
    drivers = driver_repository.get_all()

    assert len(drivers) == 1
    assert isinstance(drivers[0], DriverReading)
    assert drivers[0].id == "driver-123456789abcdef"

def test_get_by_id(driver_repository):
    driver = driver_repository.get_by_id("driver-123456789abcdef")

    assert driver is not None
    assert isinstance(driver, DriverReading)
    assert driver.name == "John Smith"

def test_get_by_id_returns_none(driver_repository):
    driver = driver_repository.get_by_id("driver-does-not-exist")
    assert driver is None