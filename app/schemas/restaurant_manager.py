from pydantic import Field
from app.schemas.users import UserReading, UserWriting, UserUpdating

class RestaurantManagerReading(UserReading):
    restaurant_id : str | None = None

class RestaurantManagerWriting(UserWriting):
    role : str = Field(default="restaurant_manager",pattern=r"^restaurant_manager$")
    restaurant_id : str | None = None

class RestaurantManagerUpdating(UserUpdating):
    pass

