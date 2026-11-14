from pydantic import Field
from app.schemas.users import UserReading, UserWriting, UserUpdating

class CustomerReading(UserReading):
    pass

class CustomerWriting(UserWriting):
    role : str = Field(default="customer",pattern=r"^customer$")

class CustomerUpdating(UserUpdating):
    pass


