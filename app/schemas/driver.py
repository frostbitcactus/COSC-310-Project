from pydantic import BaseModel, Field

DRIVER_ID_PATTERN = r"^driver-[0-9a-f]{15}$"
class DriverReading(BaseModel):
    id: str = Field(pattern = DRIVER_ID_PATTERN)
    name: str