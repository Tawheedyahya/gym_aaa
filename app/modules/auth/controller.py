import asyncio

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security.jwt_handler import (
    create_token_pair,
    store_refresh_token,
    verify_password,
)
from app.modules.auth.models import User


class AuthController:
    def _authenticate(self, email: str, password: str, db: Session) -> User:
        user = db.query(User).filter(User.email == email).first()
        if user is None or not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if user.is_suspended:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Account suspended")

        return user

    async def login(self, email: str, password: str, db: Session) -> dict:
        user = await asyncio.to_thread(self._authenticate, email, password, db)
        tokens = create_token_pair(user)
        await store_refresh_token(tokens["refresh_token"], user.id)
        return tokens