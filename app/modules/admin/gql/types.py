from uuid import UUID

import strawberry


@strawberry.type
class GymType:
    uuid: UUID
    name: str
    address: str | None = None
    mobile_number: str
    machine_code: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    timezone: str | None = None
    is_suspended: bool
    created_at: str | None   # formatted text
    updated_at: str | None