from pydantic import BaseModel, Field

# Agreed restaurant ID format: rest- followed by 15 lowercase hex characters from a uuid4.
RESTAURANT_ID_PATTERN = r"^rest-[0-9a-f]{15}$"

class Restaurant(BaseModel):

    """
        Deprecated: This class may be removed. It is only kept due to remaining dependencies 
    """

    id: str
    name: str
    cuisine: str
    address: str

class RestaurantReading(BaseModel):

    id : str = Field(pattern=RESTAURANT_ID_PATTERN)
    name: str
    cuisine : str
    rating : float 
    review_count : int
    delivery_time_min : int
    delivery_time_max : int 
    delivery_fee: float
    order_min_allowed_to_deliver: int 
    address : str
    menu_categories : list[str]

class RestaurantWriting(BaseModel):

    name: str
    cuisine : str
    rating : float = Field(ge = 0)
    review_count : int = Field(ge = 0)
    delivery_time_min : int = Field(ge = 0)
    delivery_time_max : int = Field(ge = 0)
    delivery_fee: float = Field(ge = 0)
    order_min_allowed_to_deliver: int  = Field(ge = 0)
    address : str
    menu_categories : list[str] = Field(min_length = 1)

class RestaurantUpdating(BaseModel):

    name: str | None = None 
    cuisine : str | None = None
    rating : float | None = Field(default = None, ge = 0)
    review_count : int | None = Field(default = None, ge = 0)
    delivery_time_min : int | None = Field(default = None, ge = 0)
    delivery_time_max : int | None = Field(default = None, ge = 0)
    delivery_fee: float | None = Field(default = None, ge = 0)
    order_min_allowed_to_deliver: int  | None = Field(default = None, ge = 0)
    address : str | None = None
    menu_categories : list[str] | None = None
    