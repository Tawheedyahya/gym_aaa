from pydantic import BaseModel, Field


class GymCreate(BaseModel):
    """Data needed to create a gym"""
    name: str = Field(..., min_length=10, max_length=150)
    location: str = Field(..., min_length=10, max_length=200)
    mobile_number: str = Field(..., min_length=7, max_length=15)
    machine_code: str
