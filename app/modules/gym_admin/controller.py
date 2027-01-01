import asyncio
import secrets

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import APIResponse
from app.core.security.jwt_handler import hash_password
from app.modules.models import GymMember, Member, Role, User

from .request import MemberBase


class GymAdminController:
        async def create_member(self, user: User, db: AsyncSession, data: MemberBase):
            """create member"""
            email = data.email.lower()
            try:
                # 1. use the existing login, or create one
                auth = await db.scalar(select(User).where(User.email == email))
                is_new = auth is None
                if is_new:
                    stmt=select(Role.id).where(Role.name == 'users')
                    role_id= await db.scalar(stmt)
                    if role_id is None:
                        raise HTTPException(500, "Member role not found")
                    password = await asyncio.to_thread(
                        hash_password, secrets.token_urlsafe(32)
                    )
                    auth = User(email=email, password=password, role_id=role_id)
                    db.add(auth)
                    await db.flush()   # gives auth.id

                # 2. use the existing member profile, or create one
                member = await db.scalar(select(Member).where(Member.user_id == auth.id))
                if member is None:
                    member = Member(user_id=auth.id, **data.model_dump(exclude={"email"}))
                    db.add(member)
                    await db.flush()   # gives member.id

                # 3. map to this admin's gym
                db.add(GymMember(gym_id=user.gym_id, member_id=member.id))
                await db.commit()
            except IntegrityError as exc:
                await db.rollback()
                raise HTTPException(409, "Already in this gym, or mobile number is in use") from exc
            
            return APIResponse.success("Member added", status_code=201)