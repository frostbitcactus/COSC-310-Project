from decimal import Decimal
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
    total_price: Decimal = Field(gt=0) # Not sure if we're accepting zero total price
    order_status: str = Field(default="placed", pattern="^(placed|confirmed|delivered|cancelled)$")
    items: list[OrderItem] = Field(min_length=1)
