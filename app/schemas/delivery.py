from enum import StrEnum
from pydantic import BaseModel, Field, EmailStr

ORDER_ID_PATTERN = r"^order-[0-9a-f]{15}$"
DELIVERY_ID_PATTERN = r"^delivery-[0-9a-f]{15}$"
DRIVER_ID_PATTERN = r"^driver-[0-9a-f]{15}$"

class DeliveryStatus(StrEnum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    PICKED_UP = "picked_up"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class DeliveryReading(BaseModel):
    id : str = Field(pattern = DELIVERY_ID_PATTERN)
    order_id : str = Field(pattern = ORDER_ID_PATTERN)
    driver_id : str | None = Field(default = None, pattern = DRIVER_ID_PATTERN)
    status : DeliveryStatus

class DeliveryWriting(BaseModel):
    order_id : str = Field(pattern = ORDER_ID_PATTERN)

class DeliveryUpdating(BaseModel):
    driver_id : str | None = Field(default = None, pattern = DRIVER_ID_PATTERN)
    status : DeliveryStatus | None = None

class DeliveryCustomerInfo(BaseModel):
    id : EmailStr
    name : str
    address : str