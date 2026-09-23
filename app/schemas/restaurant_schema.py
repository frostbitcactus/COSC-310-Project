import datetime
from pydantic import BaseModel, ConfigDict, Field

print(datetime.date)

class RestaurantCreate(BaseModel) : 
    model_config =  ConfigDict(extra='forbid')

    

class RestaurantUpdate(BaseModel): 
    pass

class RestaurantRead(BaseModel):
    pass

        
