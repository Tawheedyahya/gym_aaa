from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config.logger import get_logger
from app.modules.admin.request import GymCreate
from app.modules.admin.schema import Gym
from app.modules.auth.models import Gym as GymModel
from app.modules.auth.models import User

user_log = get_logger("user")


class AdminController:
    """Handle admin actions."""

    def index(self, db: Session) -> dict[str, Any]:
        """Fetch all gyms, ordered by ID.

        Args:
            db: Database session.

        Returns:
            A dictionary with `success`, `message` and `data`.
            `data` is a list of gyms, or None if there are no gyms.

        Raises:
            HTTPException: 500 if the database query fails.
        """
        try:
            gyms = db.scalars(select(GymModel).order_by(GymModel.id)).all()
            data: list[Gym] = [Gym.model_validate(gym) for gym in gyms]
            user_log.info('hiiiiiiiiiiiiiiii')
            return {
                "success": True,
                "message": "Gyms fetched successfully",
                "data": data or None,
            }
        except SQLAlchemyError as exc:
            user_log.exception("Failed to fetch gyms")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not fetch gyms",
            ) from exc

    def create(user: User,data: GymCreate,db: Session):
        pass
