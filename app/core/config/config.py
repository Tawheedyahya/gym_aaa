import os

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv(".env")

APP_ENV = os.getenv("APP_ENV", "development")

if APP_ENV not in {"development", "production", "testing"}:
    raise ValueError(f"Invalid APP_ENV: {APP_ENV}")

ENV_FILE = f".env.{APP_ENV}"


class GlobalSettings(BaseSettings):
    APP_NAME: str = "Gym Management System"
    DEBUG: bool = True
    TIMEZONE: str = "Asia/Kolkata"
    DATABASE_URL: str
    TURNSTILE_SITE_KEY: str
    TURNSTILE_SECRET_KEY: str
    REDIS_URL: str
    REDIS_PASSWORD: str
    PAYMENT_ENC_KEY: str
    # SMTP configuration
    SMTP_HOST: str
    SMTP_PORT: int = 587
    SMTP_EMAIL: str
    SMTP_PASSWORD: str
    
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        extra="ignore"
    )


global_settings = GlobalSettings()