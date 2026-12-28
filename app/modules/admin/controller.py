from typing import Any

from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config.logger import get_logger
from app.core.crypto import encrypt
from app.core.responses import APIResponse
from app.core.security.jwt_handler import hash_password
from app.modules.admin.models import GymPaymentConfig
from app.modules.admin.request import GymCreate, GymUpdate, PaymentConfigCreate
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
        """Create a gym and its owner in one transaction."""
        gym = GymModel(**data.model_dump(exclude={"email", "password"}))
        owner = User(
            email=data.email,
            password=hash_password(data.password if data.password is not None else data.email),  # use your own hash function
            role_id=2,
            gym=gym,
        )
        try:
            db.add_all([gym, owner])
            db.commit()  # the only commit
        except IntegrityError as exc:
            db.rollback()
            user_log.warning("Gym create failed: constraint violation")
            raise HTTPException(
                status.HTTP_409_CONFLICT, "Gym or user already exists with email"
            ) from exc
        except SQLAlchemyError as exc:
            db.rollback()
            user_log.exception("Gym create failed")
            raise HTTPException(
                status.HTTP_500_INTERNAL_SERVER_ERROR, "Could not create gym"
            ) from exc

        db.refresh(gym)
        user_log.info("Gym created gym_id=%s owner_id=%s by=%s", gym.id, owner.id, user.id)
        return APIResponse.success(
            "Gym created successfully",
            Gym.model_validate(gym),
            status_code=status.HTTP_201_CREATED,
        )

    def update(self, user: User, gym: GymModel, data: GymUpdate, db: Session) -> JSONResponse:
        """Update a gym."""
        values = data.model_dump(exclude={"uuid"}, exclude_none=True)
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


    def payment_config_save(self,db: Session, gym: Gym, data: PaymentConfigCreate):
        config = db.execute(
            select(GymPaymentConfig).where(GymPaymentConfig.gym_id == gym.id)
        ).scalar_one_or_none()

        created = config is None
        # A different gateway can't reuse the old gateway's keys
        new_gateway = created or config.provider != data.provider

        if new_gateway:
            required = [data.currency, data.key_id, data.key_secret]
            if data.provider != "ipay88":
                required.append(data.webhook_secret)
            if not all(required):
                raise HTTPException(422, "Enter all payment details for this gateway")

        if created:
            config = GymPaymentConfig(gym_id=gym.id)
            db.add(config)

        if new_gateway:
            config.webhook_secret_enc = None
            config.is_verified = False

        config.provider = data.provider
        if data.currency:
            config.currency = data.currency
        if data.key_id:
            config.key_id = data.key_id
            config.is_verified = False
        if data.key_secret:
            config.key_secret_enc = encrypt(data.key_secret.get_secret_value())
            config.is_verified = False
        if data.webhook_secret:
            config.webhook_secret_enc = encrypt(data.webhook_secret.get_secret_value())
            config.is_verified = False

        db.commit()
        db.refresh(config)
        return config, created
