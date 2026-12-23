import asyncio

from fastapi import Header, HTTPException, Response, status
from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.config.log_master import auth_log
from app.core.responses import APIResponse
from app.core.security.jwt_handler import (
    cache_jwt_key,
    create_token_pair,
    decode_token,
    set_refresh_cookie,
    store_refresh_token,
    verify_password,
)
from app.core.services.cache_service import file_cache
from app.modules.auth.models import User


class AuthController:
    def _authenticate(self, email: str, password: str, db: Session) -> User:
        user = db.query(User).filter(User.email == email).first()
        if user is None or not verify_password(password, user.password):
            auth_log.warning("Login failed: invalid credentials user_id=%s", user.id if user else None) 
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if user.is_suspended:
            auth_log.warning("Login blocked: account suspended user_id=%s", user.id)
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Account suspended")

        return user

    async def login(self, email: str, password: str, db: Session, response: Response, is_mobile: bool) -> dict:
        user = await asyncio.to_thread(self._authenticate, email, password, db)
        tokens = create_token_pair(user)
        await store_refresh_token(tokens["refresh_token"], user.id)
        auth_log.info("Login success user_id=%s is_mobile=%s", user.id, is_mobile)
        if is_mobile:
            return APIResponse.success("Login successful", tokens)
        refresh_token = tokens.pop("refresh_token")
        result = APIResponse.success("Login successful", tokens)
        set_refresh_cookie(result, refresh_token)
        return result
    
    async def refresh(self, token: str, db: Session,response: Response, is_mobile: bool) -> dict:
        unauthorized = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

        # 1. Validate the token itself (signature, expiry, type)
        try:
            payload = decode_token(token)
            if payload.get("type") != "refresh":
                raise InvalidTokenError("Invalid token type")
            user_id = int(payload["sub"])
            jti = payload["jti"]
        except (InvalidTokenError, KeyError, ValueError) as exc:
            auth_log.warning("Refresh failed: invalid token reason=%s", type(exc).__name__)
            raise unauthorized

        # 2. Check it is still stored (not used before, not revoked)
        cache_key = cache_jwt_key(jti)
        stored_user_id = await file_cache.get(cache_key)
        if stored_user_id is None or str(stored_user_id) != str(user_id):
            auth_log.warning("Refresh failed: token reused, revoked or mismatched user_id=%s", user_id)
            raise unauthorized

        # 3. Check the user still exists and is allowed in
        user = await asyncio.to_thread(db.get, User, user_id)
        if user is None:
            auth_log.warning("Refresh failed: user not found user_id=%s", user_id)
            raise unauthorized
        if user.is_suspended:
            auth_log.warning("Refresh blocked: account suspended user_id=%s", user_id)
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Account suspended")

        # 4. Rotate: delete the old token, issue and store a new pair
        await file_cache.delete(cache_key)
        tokens = create_token_pair(user)
        await store_refresh_token(tokens["refresh_token"], user.id)
        auth_log.info("Refresh success user_id=%s", user.id)
        if is_mobile:
            return APIResponse.success("Login successful", tokens)

        refresh_token = tokens.pop("refresh_token")
        result = APIResponse.success("Login successful", tokens)
        set_refresh_cookie(result, refresh_token)
        return result