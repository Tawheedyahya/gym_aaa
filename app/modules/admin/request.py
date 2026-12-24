from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class GymCreate(BaseModel):
    name: str = Field(..., min_length=10, max_length=150)
    location: str = Field(..., min_length=10, max_length=200)
    mobile_number: str = Field(..., min_length=7, max_length=15)
    email: EmailStr
    machine_code: str | None = None
    machine_token: str | None = None
    is_suspended: bool | None = None

    @field_validator("mobile_number")
    @classmethod
    def validate_mobile(cls, value: str):
        if not value.isdigit():
            raise ValueError("Mobile number must contain only digits")
        return value
    
class GymUpdate(GymCreate):
    uuid: UUID