from pydantic import BaseModel, ConfigDict, Field


class Gym(BaseModel):
    """A gym as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Unique ID of the gym")
    name: str = Field(description="Name of the gym")


class GymListResponse(BaseModel):
    """Response for the gym list."""

    success: bool = Field(description="Whether the request succeeded")
    message: str = Field(description="Result message")
    data: list[Gym] | None = Field(description="Gyms, or null if there are none")