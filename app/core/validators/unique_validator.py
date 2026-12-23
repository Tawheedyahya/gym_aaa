from fastapi import status
from fastapi.exceptions import HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session


class UniqueValidator:
    def __init__(self,model):
        self.model = model
    def check(self,data: BaseModel,db: Session, fields: dict[str, str]):
        for field, label in fields.items():      # key = column, value = label
            value = getattr(data, field)
            if value is None:                    # empty optional field
                continue

            column = getattr(self.model, field)
            found = db.scalar(select(self.model.id).where(column == value).limit(1))

            if found is not None:
                raise HTTPException(
                    status.HTTP_409_CONFLICT, f"{label} already exists"
                )