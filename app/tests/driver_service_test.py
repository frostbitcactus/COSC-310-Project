import pytest
from unittest.mock import Mock

from app.services.driver_service import DriverService, DriverNotFound
from app.schemas.driver import DriverReading


@pytest.fixture
def driver_repository():
    return Mock()


@pytest.fixture
def driver_service(driver_repository):
    return DriverService(driver_repository)


def test_get_all_returns_all_drivers(driver_service, driver_repository):
    drivers = [
        DriverReading(id="driver-123456789abcdef", name="John"),
        DriverReading(id="driver-abcdef123456789", name="Jane")
    ]

    driver_repository.get_all.return_value = drivers

    result = driver_service.get_all()

    assert result == drivers
    driver_repository.get_all.assert_called_once()


def test_get_by_id_returns_driver(driver_service, driver_repository):
    driver = DriverReading(
        id="driver-123456789abcdef",
        name="John"
    )

    driver_repository.get_by_id.return_value = driver

    result = driver_service.get_by_id("driver-123456789abcdef")

    assert result == driver
    driver_repository.get_by_id.assert_called_once_with(
        "driver-123456789abcdef"
    )


def test_get_by_id_raises_driver_not_found(driver_service, driver_repository):
    driver_repository.get_by_id.return_value = None

    with pytest.raises(DriverNotFound, match="Driver not found."):
        driver_service.get_by_id("driver-123456789abcdef")

    driver_repository.get_by_id.assert_called_once_with(
        "driver-123456789abcdef"
    )