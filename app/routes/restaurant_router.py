from fastapi import APIRouter, HTTPException
from app.services.restauraunt_service import RestaurantService
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import Restaurant
from app.core.config import get_restaurants_path


router = APIRouter()

@router.get("/restaurants", response_model=list[Restaurant])
def get_restaurants():
    service = RestaurantService(RestaurantRepository(get_restaurants_path()))
    restaurants = service.get_all_restaurants()

    if not restaurants:
        raise HTTPException(status_code=404, detail="No restaurants found")

    return restaurants

@router.get("/restaurants/{id}", response_model=list[Restaurant])
def get_restaurant(id : str):
    service = RestaurantService(RestaurantRepository(get_restaurants_path()))
    restaurant = service.get_restaurant_by_id(id)

    if not restaurant:
            raise HTTPException(status_code=404, detail="No restaurants found")
    return restaurant

