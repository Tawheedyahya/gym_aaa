from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.middleware.role_middleware import require_role
from app.modules.models import GymMember, User

from .controller import GymAdminController
from .request import MemberBase, MemberUpdate, ExistingMemberVerify, ExistingMemberAdd

gym_admin_routes=APIRouter()
gym_admin_controller=GymAdminController()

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
    return await gym_admin_controller.create_member(user, data, db)

@gym_admin_routes.put("/members/suspend")
async def suspend_member(
    user: Annotated[User, Depends(require_role("gym_admin"))],
    data: Annotated[MemberUpdate, Form()],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    return await gym_admin_controller.suspend_member(user=user,db=db,data=data)

@gym_admin_routes.post("/existing_member")
async def add_existing_member(
    user: Annotated[User, Depends(require_role("gym_admin"))],
    data: Annotated[ExistingMemberAdd, Form()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await gym_admin_controller.add_existing_member(user=user, db=db, data=data)

@gym_admin_routes.post("/existing_member/verify")
async def verify_existing_member(
    user: Annotated[User, Depends(require_role("gym_admin"))],
    data: Annotated[ExistingMemberVerify, Form()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await gym_admin_controller.verify_existing_member(user=user, db=db, data=data)
    