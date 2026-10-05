from pydantic import BaseModel, Field

class Restaurant(BaseModel):

    """
        Deprecated: This class may be removed. It is only kept due to remaining dependencies 
    """

    id: str
    name: str
    cuisine: str
    address: str

class RestaurantReading(BaseModel):

    id : str
    name: str
    cuisine : str
    rating : float 
    review_count : float
    delivery_time_min : int
    delivery_time_max : int 
    delivery_fee: float
    order_min_allowed_to_delivery: int 
    address : str
    menu_categories : list[str]

class RestaurantWriting(BaseModel):

    name: str
    cuisine : str
    rating : float = Field(ge = 0)
    review_count : float = Field(ge = 0)
    delivery_time_min : int = Field(ge = 0)
    delivery_time_max : int = Field(ge = 0)
    delivery_fee: float = Field(ge = 0)
    order_min_allowed_to_delivery: int  = Field(ge = 0)
    address : str = Field(ge = 0)
    menu_categories : list[str] = Field(min_length = 1)

class RestaurantUpdating(BaseModel):

    name: str 
    cuisine : str
    rating : float = Field(ge = 0)
    review_count : float = Field(ge = 0)
    delivery_time_min : int = Field(ge = 0)
    delivery_time_max : int = Field(ge = 0)
    delivery_fee: float = Field(ge = 0)
    order_min_allowed_to_delivery: int  = Field(ge = 0)
    address : str = Field(ge = 0)
    menu_categories : list[str] = Field(min_length = 1)
    