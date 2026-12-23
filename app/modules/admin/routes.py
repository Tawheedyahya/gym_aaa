from typing import Annotated, Any

from fastapi import APIRouter, Depends, Form, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.middleware.role_middleware import require_role
from app.core.validators.unique_validator import UniqueValidator
from app.modules.admin.controller import AdminController
from app.modules.admin.request import GymCreate
from app.modules.admin.schema import GymListResponse
from app.modules.auth.models import Gym, User

admin_routes: APIRouter = APIRouter()
admin_controller: AdminController = AdminController()

gym_validator = UniqueValidator(Gym) 
@admin_routes.get("/index", response_model=GymListResponse)
def index(
    user: User = Depends(require_role("super_admin")),  # noqa: B008
    db: Session = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    """List all gyms.

    Only users with the `super_admin` role can access this route.

    Returns a success flag, a message and the list of gyms
    (`data` is null when there are no gyms).
    """
    return admin_controller.index(db)

@admin_routes.post("/create")
def create(
    user: Annotated[User,Depends(require_role("super_admin"))],
    db: Annotated[Session, Depends(get_db)],
    data: Annotated[GymCreate,Form()]
):
    """ Create Gym.
    Only users with `super_admin` role can access this route
    """
    gym_validator.check(data, db, {
            "mobile_number": "Mobile number",
            "machine_code": "Machine code",
            "machine_token": "Machine token",
    })
    return admin_controller.create(user,data,db)

def rules(data: GymCreate, db: Session):
    unique_fields = {
        "mobile_number": "Mobile number",
        "machine_code": "Machine code",
    }

    for field, label in unique_fields.items():
        value = getattr(data, field)

        existing = db.execute(
            select(Gym).where(getattr(Gym, field) == value)
        ).scalar_one_or_none()

        if existing:
            raise HTTPException(
                status_code=409,
                detail=f"{label} already exists",
            )