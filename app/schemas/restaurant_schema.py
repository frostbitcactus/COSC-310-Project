import datetime
from pydantic import BaseModel, ConfigDict, Field


class RestaurantCreate(BaseModel) : 
    model_config =  ConfigDict(extra='forbid')

    name : str 
    cuisine : str
    rating : float = Field(ge = 0, le = 5)
    review_count : int  = Field(ge = 0)
    delivery_time_min : float = Field(gt = 0)
    delivery_time_max : float = Field(gt = 0)
    delivery_fee : float = Field(ge = 0)
    order_min_allowed_to_deliver : float = Field(ge = 0)
    address : str 
    menu_categories : list[str] = Field(min_length  = 1)

class RestaurantUpdate(BaseModel):  
    model_config =  ConfigDict(extra ='forbid')

    name : str | None = Field(default = None)
    cuisine : str | None = Field(default = None)
    rating : float | None =  Field(default = None)
    review_count : int | None =  Field(default = None)
    delivery_time_min : float | None =  Field(default = None)
    delivery_time_max : float | None =  Field(default = None)
    order_min_allowed_to_deliver : float | None =  Field(default = None)
    address : str | None =  Field(default = None)
    menu_categories : list[str] | None =  Field(default = None, gt = 0)

class RestaurantRead(BaseModel):
    model_config =  ConfigDict(extra='forbid')

    restaurant_id : int
    name : str
    cuisine : str
    rating : float
    review_count : int
    delivery_time_min : float
    delivery_time_max : float
    delivery_fee : float
    order_min_allowed_to_deliver : float
    address : str
    menu_categories : list[str]
    created_at : str
    updated_at : str


