from fastapi import APIRouter, HTTPException
from app.services.restauraunt_service import RestaurantService
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import Restaurant
from app.core.config import get_restaurants_path


router = APIRouter()

@router.get("/restaurants", response_model=list[Restaurant])
def get_restaurants():
    return RestaurantService(RestaurantRepository(get_restaurants_path())).get_all_restaurants() 

@router.get("/restaurants/{id}", response_model=list[Restaurant])
def get_restaurant(id : str):
    restaurant = RestaurantService(RestaurantRepository(get_restaurants_path())).get_restaurants_by_id(id)

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant
