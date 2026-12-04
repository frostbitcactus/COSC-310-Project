from datetime import datetime
from pydantic import BaseModel, Field

from app.schemas.restaurant import RESTAURANT_ID_PATTERN
from app.schemas.order_item import OrderItem
    

ORDER_ID_PATTERN = r"^order-[0-9a-f]{15}$"


class Order(BaseModel):
    order_id: str = Field(pattern=ORDER_ID_PATTERN)
    customer_id: str
    restaurant_id: str = Field(pattern=RESTAURANT_ID_PATTERN)
    creation_time: datetime
    total_price: float = Field(ge=0, allow_inf_nan=False)
    order_status: str = Field(default="placed", pattern="^(placed|confirmed|delivered|cancelled)$")
    items: list[OrderItem] = Field(min_length=1)
    restaurant_name: str | None = Field(default=None, min_length=1)
    delivery_address: str | None = Field(default=None, min_length=1)
    subtotal: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    tax: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    delivery_fee: float | None = Field(default=None, ge=0, allow_inf_nan=False)
