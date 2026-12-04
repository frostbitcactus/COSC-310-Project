from datetime import datetime
from pydantic import BaseModel, Field

from app.schemas.restaurant import RESTAURANT_ID_PATTERN
from app.schemas.order_item import OrderItem
from app.services.order_status import OrderStatus
    

ORDER_ID_PATTERN = r"^order-[0-9a-f]{15}$"


class Order(BaseModel):
    order_id: str = Field(pattern=ORDER_ID_PATTERN)
    customer_id: str
    restaurant_id: str = Field(pattern=RESTAURANT_ID_PATTERN)
    creation_time: datetime
    total_price: float = Field(ge=0, allow_inf_nan=False)
    order_status: OrderStatus = "placed"
    status_updated_at: datetime | None = None
    items: list[OrderItem] = Field(min_length=1)
