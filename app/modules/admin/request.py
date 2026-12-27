from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class GymBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=150)
    address: str = Field(min_length=3, max_length=200)
    mobile_number: str = Field(..., min_length=7, max_length=15)
    parent_gym_id: int | None = None
    latitude: float | None = None
    longitude: float | None = None
    machine_code: str | None = None
    machine_token: str | None = None
    is_suspended: bool | None = None
    password: str | None = Field(None, min_length=6, max_length=100)
    @field_validator("mobile_number")
    @classmethod
    def validate_mobile(cls, value: str):
        if not value.isdigit():
            raise ValueError("Mobile number must contain only digits")
        return value


class GymCreate(GymBase):
    email: EmailStr


class GymUpdate(GymBase):
    uuid: UUID