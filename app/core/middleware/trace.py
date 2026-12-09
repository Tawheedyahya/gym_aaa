import uuid

from app.core.config.logger import trace_id_var


async def trace_id_middleware(request, call_next):
    trace_id = uuid.uuid4().hex
    trace_id_var.set(trace_id)

    response = await call_next(request)
    response.headers["X-Trace-Id"] = trace_id
    return response