from pydantic import BaseModel


class RestaurantRevenue(BaseModel):
    restaurant_id: str
    restaurant_name: str | None = None
    revenue: float


class TopMenuItem(BaseModel):
    item_id: str
    name: str
    quantity: int


class StatusCount(BaseModel):
    status: str
    count: int
