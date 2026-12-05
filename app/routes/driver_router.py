from fastapi import APIRouter, Depends

from app.schemas.driver import DriverReading
from app.schemas.users import UserReading

from app.repositories.driver_repository import DriverRepository
from app.services.driver_service import DriverService

from app.routes.auth_router import require_roles
from app.core.config import get_driver_path


router = APIRouter(tags=["Drivers"])


def _driver_service() -> DriverService:
    return DriverService(DriverRepository(get_driver_path()))


@router.get("/drivers",
    response_model=list[DriverReading],
    summary="List all drivers",
    description="Returns drivers for restaurant managers and admins."
)
def get_drivers(current_manager: UserReading = Depends(require_roles("restaurant_manager", "admin"))) -> list[DriverReading]:
    return _driver_service().get_all()