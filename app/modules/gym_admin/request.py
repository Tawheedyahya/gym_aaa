from datetime import date
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
class MemberBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    mobile_number: str = Field(..., min_length=7, max_length=15)
    gender: Gender | None = None
    date_of_birth: date | None = None
    address: str | None = Field(None, max_length=200)
    emergency_contact: str | None = Field(None, min_length=7, max_length=15)

    @field_validator("mobile_number", "emergency_contact")
    @classmethod
    def validate_digits(cls, value: str | None):
        if value is not None and not value.isdigit():
            raise ValueError("Must contain only digits")
        return value

class MemberUpdate(BaseModel):
    uuid: UUID
    is_suspended: bool = False

class ExistingMemberAdd(BaseModel):
    uuid: UUID

class ExistingMemberVerify(BaseModel):
    uuid: UUID
    otp: str = Field(..., pattern=r"^[0-9]{6}$")