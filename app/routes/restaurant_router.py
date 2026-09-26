from fastapi import APIRouter, HTTPException
from app.services.restauraunt_service import RestaurantService
from app.repositories.restaurant_repository import RestaurantRepository


router = APIRouter()

@router.get("/restaurant")
def get_restaurants():
    return RestaurantService(RestaurantRepository("data/restaurants.json")).get_all_restaurants() 

@router.get("/restaurant/{id}")
def get_restaurant(id : str):
    return RestaurantService(RestaurantRepository("data/restaurants.json")).get_restaurant_by_id(id)
