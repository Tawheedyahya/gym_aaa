# main.py
import logging
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config.config import global_settings
from app.core.config.logger import setup_logging
from app.core.database import get_db
from app.core.exception_handler import (
    http_exception_handler,
    validation_exception_handler,
)
from app.core.graphql.graphql import graphql_router
from app.core.middleware.jwt_verify_middleware import jwt_verify_middleware
from app.core.middleware.trace import trace_id_middleware
from app.core.responses import APIResponse
from app.core.services.cache_service import redis_cache

# observers
from app.modules.admin import gym_observer  # noqa: F401
from app.modules.admin.routes import admin_routes
from app.modules.auth.routes import auth_routes
from app.modules.gym_admin.routes import gym_admin_routes

# logging
setup_logging("app.log")
logger = logging.getLogger(__name__)

app = FastAPI()

# middleware
app.middleware("http")(trace_id_middleware)
app.middleware("http")(jwt_verify_middleware)

# exception handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)


@app.get("/captcha", response_class=HTMLResponse, include_in_schema=False)
def captcha_page():
    site_key = global_settings.TURNSTILE_SITE_KEY
    return f"""
    <script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
    <div class="cf-turnstile" data-sitekey="{site_key}" data-callback="show"></div>
    <textarea id="out" rows="6" cols="60"></textarea>
    <script>
      function show(token) {{ document.getElementById("out").value = token; }}
    </script>
    """


@app.get("/", tags=["HEALTH"])
async def health(db: Annotated[Session, Depends(get_db)]) -> JSONResponse:
    try:
        db.execute(text("SELECT 1"))
        await redis_cache.set(key="health", value="ok", ttl=10)
    except Exception:
        logger.exception("Health check failed")
        return APIResponse.error(503, "Service unavailable")

    return APIResponse.success("OK", data={"database": "up", "cache": "up"})


app.include_router(auth_routes, prefix="/auth", tags=["AUTH"])
app.include_router(admin_routes, prefix="/admin", tags=["ADMIN"])
app.include_router(gym_admin_routes, prefix="/gym_admin", tags=["GYM_ADMIN"])
app.include_router(graphql_router, prefix="/graphql")