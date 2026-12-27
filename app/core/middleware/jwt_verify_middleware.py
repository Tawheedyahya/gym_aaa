from fastapi.responses import JSONResponse
from jwt import ExpiredSignatureError, InvalidTokenError

from app.core.responses import APIResponse
from app.core.security.jwt_handler import decode_token
from app.core.services.cache_service import file_cache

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
    "/test/timezone/view",
    "/graphql",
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
        token = auth[7:]
        token_payload = decode_token(token)
        if token_payload.get("type") != "access":
            return APIResponse.error(
                status_code=401,
                message="Invalid token type",
                errors="INVALID_TOKEN_TYPE",
            )
        if await file_cache.get(token) == "revoked":
            return APIResponse.error(
                status_code=401,
                message="Token revoked",
                errors="TOKEN_REVOKED",
            )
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