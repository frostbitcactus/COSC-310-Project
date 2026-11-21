from typing import Literal
from pydantic import BaseModel, Field


class CartStoredLine(BaseModel):
    menu_item_id: str
    quantity: int = Field(strict=True, ge=1, le=50)


class CartStored(BaseModel):
    id: str
    customer_email: str
    restaurant_id: str | None = None
    items: list[CartStoredLine] = Field(default_factory=list)
    status: Literal["active", "closed"] = "active"


class CartAddRequest(BaseModel):
    restaurant_id: str = Field(description="ID of the restaurant that owns the menu item.")
    menu_item_id: str = Field(description="ID of the menu item to add.")
    quantity: int = Field(default=1, strict=True, ge=1, le=50, description="Number of units to add.")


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


class CartQuantityRequest(BaseModel):
    quantity: int = Field(
        strict=True, ge=0, le=50, description="New quantity; zero removes the item from the cart."
    )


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
