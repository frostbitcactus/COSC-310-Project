from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.schemas.restaurant import RESTAURANT_ID_PATTERN

USER_ID_PATTERN = r"^user-[0-9a-f]{15}$"
PHONE_NUMBER_PATTERN = r"^\d{3}-\d{3}-\d{4}$"

UserRole = Literal["customer", "restaurant_manager", "admin"]
UserEmail = Annotated[EmailStr, AfterValidator(str.lower)]


class UserReading(BaseModel):
    id: str = Field(pattern=USER_ID_PATTERN)
    email: UserEmail
    full_name: str = Field(min_length=1)
    phone_number: str = Field(pattern=PHONE_NUMBER_PATTERN)
    address: str = Field(min_length=1)
    active: bool
    role: UserRole
    restaurant_id: str | None = Field(default=None, pattern=RESTAURANT_ID_PATTERN)

    @model_validator(mode="after")
    def only_managers_have_restaurants(self):
        if self.restaurant_id is not None and self.role != "restaurant_manager":
            raise ValueError("Only restaurant managers can be linked to a restaurant")
        return self


class StoredUser(UserReading):
    password_hash: str = Field(min_length=1)

    def to_reading(self) -> UserReading:
        return UserReading(**self.model_dump(exclude={"password_hash"}))
