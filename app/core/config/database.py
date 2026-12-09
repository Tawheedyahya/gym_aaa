from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.config.config import ENV_FILE


class DatabaseSettings(BaseSettings):
    DB_HOST: str
    DB_PORT: int = 5432
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        extra="ignore"
    )
    
db_settings = DatabaseSettings()