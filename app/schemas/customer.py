from pydantic import BaseModel, EmailStr, Field

class CustomerReading(BaseModel):
    email : str
    full_name : str
    phone_number : str
    address : str
    active : bool
    role : str

class CustomerWriting(BaseModel):
    email : EmailStr
    full_name : str
    phone_number : str = Field(pattern=r"^\d{3}-\d{3}-\d{4}$")
    address : str
    password_hash : str 
    active : bool
    role : str = Field(default="customer",pattern=r"^customer$")

class CustomerUpdating(BaseModel):
    full_name : str | None  = None
    phone_number : str | None =  Field(default=None, pattern=r"^\d{3}-\d{3}-\d{4}$")
    address : str | None = None
