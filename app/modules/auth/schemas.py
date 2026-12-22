from pydantic import AliasPath, BaseModel, ConfigDict, Field


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str | None = Field(None, validation_alias=AliasPath("role", "name"))