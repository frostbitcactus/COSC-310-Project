from pydantic import BaseModel, ConfigDict

class Restaurant(BaseModel):
    id: str
    name: str
    cuisine: str
    address: str