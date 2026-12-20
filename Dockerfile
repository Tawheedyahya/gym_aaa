FROM python:3.14-slim

# Install uv (pin a specific version instead of latest)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_PYTHON_DOWNLOADS=0 \
    UV_COMPILE_BYTECODE=1

WORKDIR /app

# ---- USER CREATION ----
RUN useradd -m -s /usr/sbin/nologin appuser

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --locked --no-dev --no-install-project

# Copy application, owned by appuser
COPY --chown=appuser:appuser . .

ENV PATH="/app/.venv/bin:$PATH"
RUN chmod +x /app/entrypoint.sh
# ---- SWITCH TO NON-ROOT USER ----
USER appuser

# Application port
EXPOSE 8000

# ---- ENTRYPOINT ----

ENTRYPOINT ["/app/entrypoint.sh"]

# Run FastAPI
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]