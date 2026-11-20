from fastapi import APIRouter, HTTPException, Path, Header, Depends, Body
from app.schemas.restaurant_manager import RestaurantManagerReading
from app.services.restaurant_manager_service import RestaurantManagerService, RestaurantManagerRepository, RestaurantAlreadyAssigned, RestaurantManagerNotFound
from app.core.config import get_restaurant_managers_path

router = APIRouter(tags=["RestaurantManager"])

def _restaurant_manager_service() -> RestaurantManagerService:
    return RestaurantManagerService(RestaurantManagerRepository(get_restaurant_managers_path()))

def _verify_current_restaurant_manager_user_email(email : str, current_user_email : str) -> None:
    if current_user_email.lower() != email.lower():
        raise HTTPException(status_code=403, detail="Forbidden: You can only access your own account.")

def _verify_current_restaurant_manager_is_active(email : str) -> None:
    try:
        restaurant_manager : RestaurantManagerReading | None= _restaurant_manager_service().get_restaurant_manager(email)

        if restaurant_manager is not None and not restaurant_manager.active:
            raise HTTPException(status_code=401, detail="Account is inactive.")

    except RestaurantManagerNotFound:
        raise HTTPException(status_code=401,detail="Invalid user credentials.")

"""Temporary authorization and authentication waiting for P1's official authentication implementation
    Delete VALID_RESTAURANT_MANAGER_EMAILS """

VALID_RESTAURANT_MANAGERS : set[str] = {
    "noah.lindqvist.yeg@gmail.com",
    "maya.deschamps.bc@gmail.com",
}

"""Temporary authorization and authentication waiting for P1's official authentication implementation
    Change function definition of get_current_user_email once P1 implemented their part"""

def get_current_user_email(current_user_email : str | None = Header(
    default=None,
    alias = "Current-User-Email",
    description= "Temporary logged-in customer email for testing"      
)) -> str:

    if not current_user_email:
        raise HTTPException(status_code=401, detail= "Authentication credentials were not provided.")

    if current_user_email.lower() not in VALID_RESTAURANT_MANAGERS:
        raise HTTPException(status_code=401, detail= "Invalid user credentials")

    _verify_current_restaurant_manager_is_active(current_user_email)
    
    return current_user_email.lower()

@router.get(
    "/restaurant_manager/{email}",
    response_model=RestaurantManagerReading,
    summary="Get restaurant manager data",
    description="Returns a singular restaurant profile by their email.",
    responses = {
        404 : {
            "description" : "No restaurant manager exists with this email address.",
            "content": {"application/json": {"example": {"detail": "Restaurant Manager not found"}}},
        }
    }
)
def get_restaurant_manager(email : str = Path(description="Email address of the restaurant manager"), current_user_email: str = Depends(get_current_user_email)) -> RestaurantManagerReading | None:
    _verify_current_restaurant_manager_user_email(email, current_user_email)
    
    try:
        return _restaurant_manager_service().get_restaurant_manager(email)
    except RestaurantManagerNotFound:
        raise HTTPException(status_code=404, detail="Restaurant Manager Not Found")