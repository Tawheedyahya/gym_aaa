from typing import Any

from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config.logger import get_logger
from app.core.responses import APIResponse
from app.modules.admin.request import GymCreate, GymUpdate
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

    def create(self, user: User, data: GymCreate, db: Session) -> JSONResponse:
        """Create a gym."""
        gym = GymModel(**data.model_dump(exclude={"email"}))
        try:
            db.add(gym)
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            user_log.warning("Gym create failed: constraint violation")
            raise HTTPException(
                status.HTTP_409_CONFLICT, "Gym could not be created"
            ) from exc

        db.refresh(gym)
        user_log.info("Gym created gym_id=%s user_id=%s", gym.id, user.id)
        return APIResponse.success(
            "Gym created successfully",
            Gym.model_validate(gym),            
            status_code=status.HTTP_201_CREATED,
        )

    def get_gym(self, uuid, db: Session) -> GymModel:
        """Find a gym by uuid, or raise 404."""
        gym = db.scalar(select(GymModel).where(GymModel.uuid == uuid))
        if gym is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Gym not found")
        return gym

    def update(self, user: User, gym: GymModel, data: GymUpdate, db: Session) -> JSONResponse:
        """Update a gym."""
        values = data.model_dump(exclude={"uuid", "email"}, exclude_none=True)
        for key, value in values.items():
            setattr(gym, key, value)   # same as gym.name = value

        try:
            db.commit()                # no db.add() needed
        except IntegrityError as exc:
            db.rollback()
            user_log.warning("Gym update failed: constraint violation")
            raise HTTPException(
                status.HTTP_409_CONFLICT, "Gym could not be updated"
            ) from exc

        db.refresh(gym)
        user_log.info("Gym updated gym_id=%s user_id=%s", gym.id, user.id)
        return APIResponse.success("Gym updated successfully", Gym.model_validate(gym))
