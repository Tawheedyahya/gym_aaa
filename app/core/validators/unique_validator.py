from typing import Any

from fastapi import HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.validators.validator import Validator


class UniqueValidator(Validator):
    """Check that values are not already used in a database table."""

    def __init__(self, model: type[Any]) -> None:
        """Set the model to check against.

        Args:
            model: SQLAlchemy model class with an `id` column, such as `GymModel`.
        """
        self.model = model

    async def check(self, data: BaseModel, db: AsyncSession, fields: dict[str, str], ignore_id: int | None = None) -> None:
        """Raise an error if any of the given values already exists.

        Fields whose value is None are skipped.

        Args:
            data: Request data holding the values to check.
            db: Database session.
            fields: Maps a field name (same in `data` and the model)
                to the label used in the error message.

        Raises:
            HTTPException: 409 if a value already exists.
            AttributeError: If a field is missing from `data` or the model.
        """
        for field, label in fields.items():
            value = getattr(data, field)
            if value is None:  # empty optional field
                continue

            column = getattr(self.model, field)
            query = select(self.model.id).where(column == value)
            if ignore_id:
                query = query.where(self.model.id != ignore_id)
            found = (await db.execute(query.limit(1))).scalar_one_or_none()

            if found is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"{label} already exists",
                )