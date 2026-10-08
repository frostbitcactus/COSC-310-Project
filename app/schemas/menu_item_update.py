from pathlib import Path

from pydantic import BaseModel, Field, field_validator, model_validator

from app.schemas.menu_item import MenuItemWriting


class MenuItemUpdating(BaseModel):
    model_config = MenuItemWriting.model_config

    # None is the default for omitted fields, not an accepted change.
    name: str | None = Field(default=None, min_length=1)
    menu_category: str | None = Field(default=None, min_length=1)
    original_price: float | None = Field(default=None, ge=0)
    description: str | None = None
    discount_fraction: float | None = Field(default=None, ge=0, le=1)
    picture_path: Path | None = None
    available: bool | None = None

    @field_validator("original_price")
    @classmethod
    def round_price(cls, value: float | None) -> float | None:
        if value is None:
            return None
        return round(value, 2)

    @model_validator(mode="after")
    def reject_explicit_null(self):
        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null; leave it out to keep its value")
        return self
