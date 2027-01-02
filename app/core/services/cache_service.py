import asyncio
import pathlib

from diskcache import Cache, JSONDisk
from redis import Redis as SyncRedis
from redis.asyncio import Redis

from app.core.config.config import global_settings

parent_dir=pathlib.Path(__file__).resolve().parents[2]

class RedisCache:
    def __init__(self):
        self._client = Redis.from_url(global_settings.REDIS_URL, decode_responses=True)

    async def get(self, key: str):
        return await self._client.get(key)

    async def set(self, *, key: str, value: str, ttl: int | None = 60):
        await self._client.set(key, value, ex=ttl)

    async def pull(self, key: str):
        return await self._client.getdel(key)

    async def delete(self, key: str):
        await self._client.delete(key)

    async def close(self):
        await self._client.aclose()
        
    async def set_if_absent(self, *, key: str, value: str, ttl: int) -> bool:
        return bool(await self._client.set(key, value, ex=ttl, nx=True))

    async def increment(self, *, key: str, ttl: int) -> int:
        async with self._client.pipeline(transaction=True) as pipe:
            pipe.incr(key)
            pipe.expire(key, ttl, nx=True)  # needs Redis 7+
            count, _ = await pipe.execute()
        return count

class FileCache:
    def __init__(self, directory: pathlib.Path = parent_dir / "storage" / "cache"):
        self._client = Cache(directory, disk=JSONDisk)

    async def get(self, key: str):
        return await asyncio.to_thread(self._client.get, key)

    async def set(self, *, key: str, value: str, ttl: int | None = 60):
        await asyncio.to_thread(self._client.set, key, value, expire=ttl)

    async def pull(self, key: str):
        return await asyncio.to_thread(self._client.pop, key)

    async def delete(self, key: str):
        await asyncio.to_thread(self._client.delete, key)

    async def close(self):
        await asyncio.to_thread(self._client.close)


redis_cache = RedisCache()
file_cache = FileCache()
sync_redis = SyncRedis.from_url(global_settings.REDIS_URL) 