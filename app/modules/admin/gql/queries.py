import json
from datetime import datetime
from zoneinfo import ZoneInfo

import strawberry
from sqlalchemy import text

from app.core.graphql.permissions import SuperAdminPermission
from app.core.services.cache_service import redis_cache
from app.modules.admin.gql.types import GymType

GYMS_CACHE_KEY = "graphql:all_gyms"
GYMS_CACHE_TTL = 120  # seconds

GYMS_SQL = text("""
    SELECT uuid, name, address, mobile_number, machine_code,
           latitude, longitude, timezone, is_suspended, created_at, updated_at
    FROM gyms
    ORDER BY name
""")


@strawberry.type
class Query:

    @strawberry.field
    def hello(self) -> str:
        return "Hello GraphQL"

    @strawberry.field(permission_classes=[SuperAdminPermission])
    async def gyms(self, info: strawberry.Info) -> list[GymType]:

        # Viewer's timezone (same default as create_token_pair)
        user = info.context["user"]
        user_timezone = "Asia/Kolkata"
        if user.role.name != "super_admin" and user.gym and user.gym.timezone:
            user_timezone = user.gym.timezone
        tz = ZoneInfo(user_timezone)

        # 1. Check Redis cache
        cached = await redis_cache.get(GYMS_CACHE_KEY)
        if cached is not None:
            gyms = json.loads(cached)
        else:
            # 2. Cache miss: fetch from PostgreSQL
            db = info.context["db"]
            result = await db.execute(GYMS_SQL)
            gyms = [dict(row) for row in result.mappings()]

            # 3. Save to Redis as a JSON string (before timezone conversion)
            await redis_cache.set(
                key=GYMS_CACHE_KEY,
                value=json.dumps(gyms, default=str),
                ttl=GYMS_CACHE_TTL,
            )

        # 4. One loop: convert, format, and return GraphQL objects
        for gym in gyms:
            for field in ("created_at", "updated_at"):
                if value := gym[field]:
                    if isinstance(value, str):      # came from Redis
                        value = datetime.fromisoformat(value)
                    gym[field] = value.astimezone(tz).strftime("%d %b %Y, %I:%M %p")

        return [GymType(**gym) for gym in gyms]


schema = strawberry.Schema(query=Query)