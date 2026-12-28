from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Form, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.middleware.role_middleware import require_role
from app.core.responses import APIResponse
from app.core.validators.unique_validator import UniqueValidator
from app.modules.admin.controller import AdminController
from app.modules.admin.request import (
    GymCreate,
    GymUpdate,
    PaymentConfigCreate,
)
from app.modules.admin.schema import GymListResponse, PaymentConfigResponse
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
    if data.parent_gym_id is not None:
        parent = db.get(Gym, data.parent_gym_id)  # search by primary key
        if parent is None:
            raise HTTPException(404, "Parent gym not found")
    return admin_controller.create(user,data,db)

@admin_routes.put("/update")
def update(
    user: Annotated[User, Depends(require_role("super_admin"))],
    db: Annotated[Session, Depends(get_db)],
    data: Annotated[GymUpdate, Form()],
):
    # 1. uuid -> find the gym
    gym = db.scalar(select(Gym).where(Gym.uuid == data.uuid))
    if gym is None:
        raise HTTPException(404, "Gym not found")

    # 2     . check duplicates, skipping THIS gym
    gym_validator.check(data, db, {
        "mobile_number": "Mobile number",
        "machine_code": "Machine code",
        "machine_token": "Machine token",
    }, ignore_id=gym.id)          # not user.id
    if data.parent_gym_id is not None:
            parent = db.get(Gym, data.parent_gym_id)  # search by primary key
            if parent is None:
                raise HTTPException(404, "Parent gym not found")
    # 3. update (note the order)
    return admin_controller.update(user, gym, data, db)



@admin_routes.post(
    "/payment_config/{gym_uuid}",
)
def payment_config(
    gym_uuid: UUID,
    user: Annotated[User, Depends(require_role("super_admin"))],
    db: Annotated[Session, Depends(get_db)],
    data: Annotated[PaymentConfigCreate, Form()],
):
    gym = db.execute(select(Gym).where(Gym.uuid == gym_uuid)).scalar_one_or_none()
    if gym is None:
        raise HTTPException(404, "Gym not found")

    config, created = admin_controller.payment_config_save(db, gym, data)

    return APIResponse.success(
        message="Payment config created" if created else "Payment config updated",
        data=PaymentConfigResponse.model_validate(config),  # removes the secrets
        status_code=201 if created else 200,
    )
     