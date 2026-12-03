from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, field_validator

from app.schemas.restaurant import RESTAURANT_ID_PATTERN

PicturePath = Annotated[Path, PlainSerializer(lambda path: path.as_posix().replace("\\", "/"), when_used="json")]

MENU_ITEM_ID_PATTERN = "^menu-[0-9a-f]{15}$"


class MenuItemWriting(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        allow_inf_nan=False,
    )

    name: str = Field(min_length=1)
    menu_category: str = Field(min_length=1)
    original_price: float = Field(ge=0)
    description: str
    discount_fraction: float = Field(default=0.0, ge=0, le=1)
    picture_path: PicturePath
    available: bool = True

    @field_validator("original_price")
    @classmethod
    def round_price(cls, value: float) -> float:
        return round(value, 2)


class MenuItem(MenuItemWriting):

    model_config = ConfigDict(extra="ignore")

    id: str = Field(pattern=MENU_ITEM_ID_PATTERN)
    restaurant_id: str = Field(pattern=RESTAURANT_ID_PATTERN)


class MenuItemReading(MenuItem):

    discounted_price: float = Field(ge=0)
    is_discounted: bool
