# app/core/responses.py
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


class APIResponse:
    @staticmethod
    def success(message: str, data=None, status_code: int = 200):
        return JSONResponse(
            status_code=status_code,
            content={
                "success": True,
                "status": status_code,
                "message": message,
                "data": jsonable_encoder(data),
            },
        )

    @staticmethod
    def error(status_code: int, message: str|None=None, errors=None, headers=None):
        content = {
            "success": False,
            "status": status_code,
            "message": message,
        }
        if errors:
            content["errors"] = errors

        return JSONResponse(status_code=status_code, content=content, headers=headers)