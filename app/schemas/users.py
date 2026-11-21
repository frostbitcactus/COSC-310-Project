from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints, model_validator

from app.schemas.restaurant import RESTAURANT_ID_PATTERN

PHONE_NUMBER_PATTERN = r"^\d{3}-\d{3}-\d{4}$"

UserRole = Literal["customer", "restaurant_manager", "admin"]
UserEmail = Annotated[EmailStr, AfterValidator(str.lower)]
NonBlankText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class UserReading(BaseModel):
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


class UserRegistration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: UserEmail
    full_name: NonBlankText
    phone_number: str = Field(pattern=PHONE_NUMBER_PATTERN)
    address: NonBlankText
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: UserEmail
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: UserReading

class UserUpdating(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name : str | None  = Field(default=None, min_length=1)
    phone_number : str | None =  Field(default=None, pattern=r"^\d{3}-\d{3}-\d{4}$")
    address: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def reject_explicit_null(self):
        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null, leave it out to keep its value")
        return self
