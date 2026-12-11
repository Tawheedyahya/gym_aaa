
import httpx
from fastapi import HTTPException

from app.core.config.config import global_settings

SECRET_KEY = global_settings.TURNSTILE_SECRET_KEY
VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"


def verify_turnstile(token: str) -> None:
    try:
        res = httpx.post(
            VERIFY_URL,
            data={"secret": SECRET_KEY, "response": token},
            timeout=10,
        )
        res.raise_for_status()
        result = res.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(503, "Captcha service unavailable")

    if not result.get("success"):
        raise HTTPException(400, "Captcha verification failed")