from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Form, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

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
async def index(
    user: User = Depends(require_role("super_admin")),  # noqa: B008
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    """List all gyms"""
    return await admin_controller.index(db)


@admin_routes.post("/gyms")
async def create(
    user: Annotated[User, Depends(require_role("super_admin"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    data: Annotated[GymCreate, Form()],
):
    """ Create Gym.
    Only users with `super_admin` role can access this route
    """
    # run_sync lets your existing sync validator work with AsyncSession
    await gym_validator.check(data, db, {
        "mobile_number": "Mobile number",
        "machine_code": "Machine code",
        "machine_token": "Machine token",
    })
    if data.parent_gym_id is not None:
        parent = await db.get(Gym, data.parent_gym_id)  # search by primary key
        if parent is None:
            raise HTTPException(404, "Parent gym not found")
    return await admin_controller.create(user, data, db)


@admin_routes.put("/gyms")
async def update(
    user: Annotated[User, Depends(require_role("super_admin"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    data: Annotated[GymUpdate, Form()],
):
    # 1. uuid -> find the gym
    gym = await db.scalar(select(Gym).where(Gym.uuid == data.uuid))
    if gym is None:
        raise HTTPException(404, "Gym not found")

    # 2. check duplicates, skipping THIS gym
    await gym_validator.check(data, db, {
        "mobile_number": "Mobile number",
        "machine_code": "Machine code",
        "machine_token": "Machine token",
    }, ignore_id=gym.id)          
    if data.parent_gym_id is not None:
        parent = await db.get(Gym, data.parent_gym_id)  # search by primary key
        if parent is None:
            raise HTTPException(404, "Parent gym not found")
    # 3. update (note the order)
    return await admin_controller.update(user, gym, data, db)


@admin_routes.post("/payment_config/{gym_uuid}")
async def payment_config(
    gym_uuid: UUID,
    user: Annotated[User, Depends(require_role("super_admin"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    data: Annotated[PaymentConfigCreate, Form()],
):
    gym = (await db.execute(select(Gym).where(Gym.uuid == gym_uuid))).scalar_one_or_none()
    if gym is None:
        raise HTTPException(404, "Gym not found")

    config, created = await admin_controller.payment_config_save(db, gym, data)

    return APIResponse.success(
        message="Payment config created" if created else "Payment config updated",
        data=None,  # removes the secrets
        status_code=201 if created else 200,
    )


