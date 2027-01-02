import asyncio
import secrets

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import APIResponse
from app.core.security.jwt_handler import hash_password
from app.core.services.cache_service import redis_cache
from app.modules.models import GymMember, Member, Role, User
from app.modules.services.email.email_service import SMTPEmail

from .request import ExistingMemberAdd, ExistingMemberVerify, MemberBase, MemberUpdate

OTP_TTL = 600          # code is valid for 10 minutes
RESEND_COOLDOWN = 60   # one email per minute
MAX_ATTEMPTS = 5
ATTEMPT_WINDOW = 3600  # 5 guesses per hour, even if the code is resent
email_service = SMTPEmail()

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

        async def suspend_member(self,user: User,db: AsyncSession,data: MemberUpdate):
            stmt = select(GymMember).where(GymMember.uuid == data.uuid)
            result = await db.execute(stmt)
            gym_member = result.scalar_one_or_none()
            # rules check
            self.update_member_rules(gym_member, user)
            gym_member.is_suspended = True
            # commit
            await db.commit()
            await db.refresh(gym_member)
            return APIResponse.success(
                "Member suspended successfully",
                status_code=200
            )

        @staticmethod
        def update_member_rules(gym_member: GymMember | None,user: User):
            if gym_member is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Member not found")
            if gym_member.gym_id != user.gym_id:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="You are not authorized to suspend this member")
            if gym_member.is_suspended:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="This member is already suspended")

        async def _get_addable_member(self, user: User, db: AsyncSession, uuid) -> Member:
            member = await db.scalar(select(Member).where(Member.uuid == uuid))
            if member is None:
                raise HTTPException(404, "Member does not exist")

            linked = await db.scalar(
                select(GymMember).where(
                    GymMember.gym_id == user.gym_id,
                    GymMember.member_id == member.id,
                )
            )
            if linked is not None:
                raise HTTPException(409, "Member is already associated with this gym")
            return member

        async def add_existing_member(self, user: User, db: AsyncSession, data: ExistingMemberAdd):
            """step 1: email a code to the member"""
            member = await self._get_addable_member(user, db, data.uuid)
            email = await db.scalar(select(User.email).where(User.id == member.user_id))

            base = f"gym:{user.gym_id}:member:{member.id}"
            if not await redis_cache.set_if_absent(
                key=f"{base}:cooldown", value="1", ttl=RESEND_COOLDOWN
            ):
                raise HTTPException(429, "Please wait before requesting another code")

            otp = f"{secrets.randbelow(1_000_000):06d}"
            await redis_cache.set(key=f"{base}:otp", value=otp, ttl=OTP_TTL)

            try:
                await email_service.send(
                    email,
                    "Your gym verification code",
                    f"Your code is {otp}. It expires in 10 minutes.\n"
                    "Share it with the gym only if you want to join it.",
                )
            except Exception as exc:
                await redis_cache.delete(f"{base}:otp")
                await redis_cache.delete(f"{base}:cooldown")
                raise HTTPException(502, "Could not send the verification email") from exc

            return APIResponse.success("Verification code sent", status_code=200)

        async def verify_existing_member(self, user: User, db: AsyncSession, data: ExistingMemberVerify):
            """step 2: check the code, then link the member to the gym"""
            member = await self._get_addable_member(user, db, data.uuid)
            base = f"gym:{user.gym_id}:member:{member.id}"

            attempts = await redis_cache.increment(key=f"{base}:attempts", ttl=ATTEMPT_WINDOW)
            if attempts > MAX_ATTEMPTS:
                raise HTTPException(429, "Too many attempts, try again later")

            stored = await redis_cache.get(f"{base}:otp")
            if stored is None or not secrets.compare_digest(stored, data.otp):
                raise HTTPException(400, "Invalid or expired code")

            # atomic consume, so the code works only once
            if await redis_cache.pull(f"{base}:otp") != data.otp:
                raise HTTPException(400, "Invalid or expired code")

            db.add(GymMember(gym_id=user.gym_id, member_id=member.id))
            try:
                await db.commit()
            except IntegrityError as exc:
                await db.rollback()
                raise HTTPException(409, "Member is already associated with this gym") from exc

            await redis_cache.delete(f"{base}:attempts")
            return APIResponse.success("Existing member added to your gym", status_code=201)