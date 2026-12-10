import logging
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config.logger import get_logger, setup_logging
from app.core.database import get_db
from app.core.middleware.jwt_verify_middleware import jwt_verify_middleware
from app.core.middleware.trace import trace_id_middleware
from app.modules.auth.routes import auth_routes

setup_logging("app.log")
logger = logging.getLogger(__name__)
user_log=get_logger('user')
payment_log=get_logger('payment')
app = FastAPI()
app.middleware("http")(trace_id_middleware)
app.middleware("http")(jwt_verify_middleware)

                      
@app.get("/")
def health(db: Annotated[Session, Depends(get_db)]) -> JSONResponse:
    try:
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
    return JSONResponse({"success": True, "data": {"status": "ok", "database": "up"}})

app.include_router(auth_routes,prefix='/auth')