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
