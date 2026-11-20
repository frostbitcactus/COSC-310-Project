from pathlib import Path
from pydantic import BaseModel, Field
from app.schemas.menu_item import MENU_ITEM_ID_PATTERN
    
class OrderItem(BaseModel):
    name: str
    item_id: str = Field(pattern=MENU_ITEM_ID_PATTERN)
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0, allow_inf_nan=False)