from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.modules.admin.request import PaymentConfigBase


class Gym(BaseModel):
    """A gym as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    uuid: UUID = Field(description="uuid of created gym")
    name: str = Field(description="Name of the gym")


class GymListResponse(BaseModel):
    """Response for the gym list."""

    success: bool = Field(description="Whether the request succeeded")
    message: str = Field(description="Result message")
    data: list[Gym] | None = Field(description="Gyms, or null if there are none")

class PaymentConfigResponse(PaymentConfigBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    gym_id: int
    is_verified: bool