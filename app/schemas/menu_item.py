from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator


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
    discount_fraction: float = Field(default=0, ge=0, le=1)
    picture_path: Path
    available: bool = True

    @field_validator("original_price")
    @classmethod
    def round_price(cls, value: float) -> float:
        return round(value, 2)
