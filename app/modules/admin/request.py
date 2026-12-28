from typing import Literal
from uuid import UUID
from zoneinfo import available_timezones

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_validator,
    model_validator,
)

Provider = Literal["razorpay", "curlec", "hitpay", "ipay88"]
Currency = Literal["INR", "MYR", "SGD"]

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
    timezone: str = "Asia/Kolkata"
    @field_validator("mobile_number")
    @classmethod
    def validate_mobile(cls, value: str):
        if not value.isdigit():
            raise ValueError("Mobile number must contain only digits")
        return value
    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str):
        if value not in available_timezones():
            raise ValueError("Invalid timezone")
        return value


class GymCreate(GymBase):
    email: EmailStr


class GymUpdate(GymBase):
    uuid: UUID

class PaymentConfigBase(BaseModel):
    provider: Provider
    currency: Currency
    key_id: str = Field(..., min_length=3, max_length=100)


class PaymentConfigCreate(BaseModel):
    provider: Provider
    currency: Currency | None = None
    key_id: str | None = Field(None, min_length=3, max_length=100)
    key_secret: SecretStr | None = Field(None, min_length=3)
    webhook_secret: SecretStr | None = Field(None, min_length=3)

    @field_validator("currency", "key_id", "key_secret", "webhook_secret", mode="before")
    @classmethod
    def blank_to_none(cls, value):
        return None if value == "" else value


class PaymentConfigResponse(PaymentConfigBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    gym_id: int
    is_verified: bool