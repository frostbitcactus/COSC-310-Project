from fastapi import APIRouter, HTTPException
from app.services.restauraunt_service import RestaurantService # Not sure why Restaurant Service file is misspelled
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.restaurant import Restaurant, RestaurantReading, RestaurantWriting, RestaurantUpdating
from app.core.config import get_restaurants_path


router = APIRouter()

@router.get("/restaurants", response_model=list[RestaurantReading])
def get_restaurants(
    name: str | None = None,
    cuisine: str | None = None
):
    service = RestaurantService(
        RestaurantRepository(get_restaurants_path())
    )

    return service.get_all_restaurants(
        name=name,
        cuisine=cuisine
    )

@router.get("/restaurants/{restaurant_id}", response_model=RestaurantReading)
def get_restaurant(restaurant_id: str):
    restaurant = RestaurantService(RestaurantRepository(get_restaurants_path())).get_restaurant_by_id(restaurant_id)

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    return restaurant

@router.post("/restaurants", response_model = RestaurantReading, status_code = 201)
def create_restaurant(restaurant_data : RestaurantWriting) -> RestaurantReading:
    service = RestaurantService(RestaurantRepository(get_restaurants_path()))
    restaurant = service.create_restaurant(restaurant_data)

    if restaurant is None:
          raise HTTPException(status_code=422, detail="Restaurant Data is not valid to create a Restaurant")

    return restaurant

@router.patch("/restaurants/{restaurant_id}", response_model = RestaurantReading)
def update_restaurant(restaurant_id : str, restaurant_data : RestaurantUpdating) -> RestaurantReading:
    service = RestaurantService(RestaurantRepository(get_restaurants_path()))

    try:
        restaurant = service.update_restaurant(restaurant_id, restaurant_data)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant is not found")

    return restaurant 
    



