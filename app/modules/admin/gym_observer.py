from sqlalchemy import event

from app.core.services.cache_service import redis_cache
from app.modules.auth.models import Gym

CACHE_KEY = "graphql:all_gyms"


@event.listens_for(Gym, "after_insert")
def gym_created(mapper, connection, target):
    redis_cache.delete(CACHE_KEY)


@event.listens_for(Gym, "after_update")
def gym_updated(mapper, connection, target):
    redis_cache.delete(CACHE_KEY)


@event.listens_for(Gym, "after_delete")
def gym_deleted(mapper, connection, target):
    redis_cache.delete(CACHE_KEY)