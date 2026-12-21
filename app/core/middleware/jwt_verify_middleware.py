from fastapi.responses import JSONResponse
from jwt import ExpiredSignatureError, InvalidTokenError

from app.core.security.jwt_handler import decode_token

PUBLIC_PATHS = {
    "/",
    "/auth/login",
    "/captcha",
    "/docs",
    "/docs/",
    "/openapi.json",
    "/favicon.ico",
    "/auth/refresh",
    "/test/timezone",
    "/test/timezone/view"
}


def _unauthorized(message: str, code: str) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"success": False, "error": {"code": code, "message": message}},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def jwt_verify_middleware(request, call_next):
    if request.url.path in PUBLIC_PATHS:
        return await call_next(request)

    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return _unauthorized("Not authenticated", "NOT_AUTHENTICATED")

    try:
        decode_token(auth[7:])
    except ExpiredSignatureError:
        return _unauthorized("Token expired", "TOKEN_EXPIRED")
    except InvalidTokenError:
        return _unauthorized("Invalid token", "TOKEN_INVALID")

    return await call_next(request)