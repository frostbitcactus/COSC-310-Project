from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserReading(BaseModel):
    email : EmailStr
    full_name : str
    phone_number : str
    address : str
    active : bool
    role : str

class UserWriting(BaseModel):
    email : EmailStr
    full_name : str
    phone_number : str = Field(pattern=r"^\d{3}-\d{3}-\d{4}$")
    address: str = Field(min_length=1)
    password_hash : str 
    active : bool
    role : str

class UserUpdating(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name : str | None  = None
    phone_number : str | None =  Field(default=None, pattern=r"^\d{3}-\d{3}-\d{4}$")
    address: str | None = Field(default=None, min_length=1)

