import asyncio
import json
from contextlib import contextmanager

from fastapi import Response

from app.core.database import get_db
from app.modules.auth.controller import AuthController


async def get_super_admin_token() -> str:
    with contextmanager(get_db)() as db:  
        result = await AuthController().login(
            email="admin@example.com",
            password="admin123",
            db=db,
            response=Response(),
            is_mobile=True,  # keeps both tokens in the body
        )
        decode = json.loads(result.body)   
        return decode["data"]["access_token"]


if __name__ == "__main__":
    token = asyncio.run(get_super_admin_token())
    print(f"Super admin token: {token}")