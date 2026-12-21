import logging
from typing import Annotated
from uuid import uuid4  # add to your imports
from zoneinfo import ZoneInfo

from fastapi import Depends, FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config.config import global_settings
from app.core.config.logger import get_logger, setup_logging
from app.core.database import get_db
from app.core.middleware.jwt_verify_middleware import jwt_verify_middleware
from app.core.middleware.trace import trace_id_middleware
from app.core.services.cache_service import redis_cache
from app.modules.admin.routes import admin_routes
from app.modules.auth.routes import auth_routes

# logging
setup_logging("app.log")
logger = logging.getLogger(__name__)
user_log=get_logger('user')
payment_log=get_logger('payment')


app = FastAPI()
app.middleware("http")(trace_id_middleware)
app.middleware("http")(jwt_verify_middleware)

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
@app.get("/",tags=["HEALTH"])
async def health(db: Annotated[Session, Depends(get_db)]) -> JSONResponse:
    try:
        await redis_cache.set(key='yahi',value='dev',ttl=None)
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "error": {
                    "code": "DB_UNAVAILABLE",
                    "message": "Database is not reachable",
                    "details": None,
                },
            },
        )
    return JSONResponse({"success": True, "data": {"status": "ok", "database": "up","value" : (await redis_cache.pull("yahi")) + (await redis_cache.get("yahi") or "n")}})

app.include_router(auth_routes,prefix='/auth',tags=['AUTH'])
app.include_router(admin_routes,prefix='/admin',tags=['ADMIN'])

@app.get("/test/timezone", tags=["TEST"])
def test_timezone(db: Annotated[Session, Depends(get_db)]):
    results = []

    for tz in ("Asia/Kolkata", "Asia/Kuala_Lumpur"):
        # set the timezone for this transaction only
        db.execute(text("SELECT set_config('timezone', :tz, true)"), {"tz": tz})

        # insert and read back before committing
        row = db.execute(
            text(
                "INSERT INTO roles (name) VALUES (:name) "
                "RETURNING id, name, created_at"
            ),
            {"name": f"test_{uuid4().hex[:8]}"},
        ).mappings().one()

        results.append(row)
        db.commit()  # the timezone setting ends here

    return {"success": True, "data": results}

@app.get("/test/timezone/view", tags=["TEST"])
def view_timezone(db: Annotated[Session, Depends(get_db)]):
    rows = db.execute(
        text("SELECT id, name, created_at FROM roles ORDER BY id DESC LIMIT 2")
    ).mappings().all()

    zones = ("Asia/Kolkata", "Asia/Kuala_Lumpur")
    results = []

    # reversed, so the older row comes first
    for row, tz in zip(reversed(rows), zones):
        results.append(
            {
                "id": row["id"],
                "name": row["name"],
                "timezone": tz,
                "created_at": row["created_at"].astimezone(ZoneInfo(tz)),
            }
        )

    return {"success": True, "data": results}