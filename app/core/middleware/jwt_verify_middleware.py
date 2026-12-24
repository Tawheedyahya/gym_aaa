from fastapi.responses import JSONResponse
from jwt import ExpiredSignatureError, InvalidTokenError

from app.core.responses import APIResponse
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





async def jwt_verify_middleware(request, call_next):
    if request.method == "OPTIONS" or request.url.path in PUBLIC_PATHS:
        return await call_next(request)

    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return APIResponse.error(
            status_code=401,
            message="Not authenticated",
            errors="NOT_AUTHENTICATED",
        )

    try:
        decode_token(auth[7:])
    except ExpiredSignatureError:
        return APIResponse.error(
            status_code=401,
            message="Token expired",
            errors="TOKEN_EXPIRED",
        )
    except InvalidTokenError:
        return APIResponse.error(
            status_code=401,
            message="Invalid token",
            errors="TOKEN_INVALID",
        )

    return await call_next(request)