# app/core/exception_handler.py
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.responses import APIResponse


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = {}

    for error in exc.errors():
        field = str(error["loc"][-1])
        message = (
            error["msg"]
            .replace("Value error, ", "")
            .replace("String", field, 1)
            .replace("Field", field, 1)
        )
        errors.setdefault(field, []).append(message)

    return APIResponse.error(422, "Validation failed", errors)


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return APIResponse.error(exc.status_code, errors=exc.detail, headers=exc.headers)