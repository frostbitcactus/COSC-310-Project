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


class CartAddRequest(BaseModel):
    restaurant_id: str = Field(description="ID of the restaurant that owns the menu item.")
    menu_item_id: str = Field(description="ID of the menu item to add.")
    quantity: int = Field(default=1, ge=1, le=50, description="Number of units to add.")


class CartQuantityRequest(BaseModel):
    quantity: int = Field(
        ge=0,
        le=50,
        description="New quantity; zero removes the item from the cart.",
    )
