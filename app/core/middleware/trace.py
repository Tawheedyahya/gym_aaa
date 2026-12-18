import uuid

from starlette.requests import Request

from app.core.config.logger import trace_id_var


async def trace_id_middleware(request: Request, call_next):
    trace_id = request.headers.get("X-Trace-ID") or str(uuid.uuid4())

    token = trace_id_var.set(trace_id)

    try:
        response = await call_next(request)
        response.headers["X-Trace-ID"] = trace_id
        return response
    finally:
        trace_id_var.reset(token)