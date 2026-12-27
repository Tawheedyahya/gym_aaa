import asyncio
import json

import strawberry
from sqlalchemy import text

from app.core.graphql.permissions import SuperAdminPermission
from app.core.services.cache_service import redis_cache
from app.modules.admin.gql.types import GymType

GYMS_CACHE_KEY = "graphql:all_gyms"
GYMS_CACHE_TTL = 120  # seconds

GYMS_SQL = text("""
    SELECT uuid, name, address, mobile_number, machine_code,
           latitude, longitude, timezone, is_suspended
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

        # 1. Check Redis cache
        cached = await redis_cache.get(GYMS_CACHE_KEY)
        if cached is not None:
            return [GymType(**gym) for gym in json.loads(cached)]

        # 2. Cache miss: fetch from PostgreSQL in a thread
        db = info.context["db"]

        def fetch():
            return [dict(row) for row in db.execute(GYMS_SQL).mappings()]

        gyms = await asyncio.to_thread(fetch)

        # 3. Save to Redis as a JSON string
        await redis_cache.set(
            key=GYMS_CACHE_KEY,
            value=json.dumps(gyms, default=str),
            ttl=GYMS_CACHE_TTL,
        )

        # 4. Return GraphQL objects
        return [GymType(**gym) for gym in gyms]


schema = strawberry.Schema(query=Query)