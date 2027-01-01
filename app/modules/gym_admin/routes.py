from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.middleware.role_middleware import require_role
from app.modules.models import User

from .controller import GymAdminController
from .request import MemberBase

gym_admin_routes=APIRouter()
admin_controller=GymAdminController()

@gym_admin_routes.post("/members")
async def create_members(
    user: Annotated[User, Depends(require_role("gym_admin"))],
    data: Annotated[MemberBase, Form()],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    stmt = select(User.id).where(User.email == data.email.lower())
    member = await db.scalar(stmt)
    if member is not None:
        raise HTTPException(409, "Member already exists")
    return await admin_controller.create_member(user, data, db)

@gym_admin_routes.put("/members")
async def update_members(
    user: Annotated[User, Depends(require_role("gym_admin"))]
):
    pass

@gym_admin_routes.post("/existing_member")
async def add_exisiting_member(
    user: Annotated[User, Depends(require_role("gym_admin"))],
):
    pass