from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.config.config import ENV_FILE


class JwtSettings(BaseSettings):
    JWT_SECRET: str 
    JWT_ALGORITHM: str 
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    model_config = SettingsConfigDict(
        env_file= ENV_FILE,
        extra = 'ignore'
    )

@lru_cache
def get_jwt_settings() -> JwtSettings:
    return JwtSettings()