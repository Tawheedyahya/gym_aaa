from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security.jwt_handler import current_user
from app.modules.auth.models import Gym, User

DEFAULT_TZ = "Asia/Kolkata"


def get_user_tz(
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ZoneInfo:
    name = DEFAULT_TZ

    if user.gym_id:
        gym = db.get(Gym, user.gym_id)
        if gym and gym.timezone:
            name = gym.timezone

    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        return ZoneInfo(DEFAULT_TZ)