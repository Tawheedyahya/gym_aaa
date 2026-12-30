from datetime import timedelta
from typing import Annotated
from uuid import uuid4

import jwt
from fastapi import Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.core.config.jwt import get_jwt_settings
from app.core.config.logger import get_logger
from app.core.database import get_db
from app.core.services.cache_service import file_cache
from app.helper.helper import utc_now
from app.modules.auth.models import User

_ctx = CryptContext(schemes=["bcrypt"])

bearer_scheme = HTTPBearer()    # your login route
optional_bearer_scheme = HTTPBearer(auto_error=False)

REFRESH_COOKIE='refresh_token'
REFRESH_MAX_AGE=60 * 60 * 24 * 7


def create_token(data: dict, expires_delta: timedelta | None = None,  token_type: str = "access",
) -> str:
    settings = get_jwt_settings()
    now = utc_now()
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode = {
        **data,
        "iat": now,
        "exp": expire,
        "type": token_type,
        "jti": str(uuid4()),
    }
    return jwt.encode(
        to_encode,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_token(token: str) -> dict:
    settings = get_jwt_settings()
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])


async def current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
)-> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        token = credentials.credentials
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise InvalidTokenError("Invalid token type")
        user_id = int(payload["sub"])
    except (InvalidTokenError, KeyError, ValueError):
        raise unauthorized
    if await file_cache.get(token):    # add this
        raise unauthorized

    user = await db.get(User, user_id, options=[joinedload(User.role), selectinload(User.gym)])
    if user is None:
        raise unauthorized

    if user.is_suspended:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account suspended")

    return user


def hash_password(password: str) -> str:
    return _ctx.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return _ctx.verify(password, hashed)


async def store_refresh_token(refresh_token: str, user_id: int):
    payload = decode_token(refresh_token)

    jti = payload["jti"]

    await file_cache.set(
        key=f"auth:refresh:{jti}",
        value=str(user_id),
        ttl=7 * 24 * 60 * 60,
    )


def create_token_pair(user: User) -> dict:
    auth_logger=get_logger('auth')
    auth_logger.info('enter create_pair token')
    role_name = user.role.name if user.role else None
    timezone = "Asia/Kolkata"
    if role_name != "super_admin" and user.gym and user.gym.timezone:
        timezone = user.gym .timezone
    access_token = create_token(
        {
            "sub": str(user.id),
            "role": role_name,
            "timezone":timezone
        },
        expires_delta=timedelta(hours=1),
        token_type="access",
    )
    auth_logger.info('enter create_pair token done')
    refresh_token = create_token(
        {
            "sub": str(user.id),
            "role": role_name,
        },
        expires_delta=timedelta(days=7),
        token_type="refresh",
    )
    auth_logger.info('enter create_pair token refresh')
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


def cache_jwt_key(jti: str)->str:
    return f"auth:refresh:{jti}"


def set_refresh_cookie(response: Response, token: str):
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=token,
        max_age=REFRESH_MAX_AGE,
        path='/',
        httponly=True,
        secure=True,
        samesite='none',
    )


async def optional_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(optional_bearer_scheme)
    ],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User | None:

    if credentials is None:
        return None

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        token = credentials.credentials
        payload = decode_token(token)

        if payload.get("type") != "access":
            raise InvalidTokenError("Invalid token type")

        user_id = int(payload["sub"])

    except (InvalidTokenError, KeyError, ValueError):
        raise unauthorized

    user = await db.get(User, user_id, options=[joinedload(User.role), selectinload(User.gym)])

    if user is None:
        raise unauthorized

    if user.is_suspended:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Account suspended"
        )

    return user