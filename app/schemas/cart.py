from typing import Literal

from pydantic import BaseModel, Field


class CartStoredLine(BaseModel):
    menu_item_id: str
    quantity: int = Field(ge=1, le=50)


class CartStored(BaseModel):
    id: str
    customer_email: str
    restaurant_id: str | None = None
    items: list[CartStoredLine] = Field(default_factory=list)
    status: Literal["active", "closed"] = "active"


class CartResponseLine(BaseModel):
    item_id: str
    name: str
    quantity: int
    effective_price: str
    line_total: str
    available: bool


class CartResponse(BaseModel):
    cart_id: str
    restaurant_id: str | None = None
    items: list[CartResponseLine] = Field(default_factory=list)
    subtotal: str
    tax: str
    delivery_fee: str
    total: str
