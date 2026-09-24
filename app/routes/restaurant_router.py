from fastapi import APIRouter
from app.services.restaurant_services import RestaurantService

router = APIRouter()

@router.get("/restaurant")
def get_restaurants():
    return RestaurantService().get_restaurants() 

@router.get("/restaurant/{restaurant_id}")
def get_restaurant(restaurant_id : int):
    return  RestaurantService().get_restaurant_by_id(restaurant_id)
