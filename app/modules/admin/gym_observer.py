from sqlalchemy import event

from app.core.services.cache_service import sync_redis
from app.modules.auth.models import Gym

CACHE_KEY = "graphql:all_gyms"



@event.listens_for(Gym, "after_insert")
@event.listens_for(Gym, "after_update")
@event.listens_for(Gym, "after_delete")
def clear_gym_cache(mapper, connection, target):
    sync_redis.delete(CACHE_KEY)