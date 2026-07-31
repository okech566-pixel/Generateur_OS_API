from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings
from pydantic import model_validator


class Settings(BaseSettings):
    APP_NAME: str = "Generateur_OS_API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    DATABASE_URL: str = "postgresql+psycopg://user:password@localhost:5432/generateur_os"

    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    CORS_ORIGINS: List[str] = ["*"]

    BACKUP_DIR: str = "./backups"
    LOG_LEVEL: str = "INFO"

    @property
    def backup_path(self) -> Path:
        return Path(self.BACKUP_DIR)

    @model_validator(mode="after")
    def _normalize_database_url(self) -> "Settings":
        url = self.DATABASE_URL
        if url.startswith("postgresql+psycopg2://"):
            url = url.replace("postgresql+psycopg2://", "postgresql+psycopg://", 1)
        elif url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+psycopg://", 1)
        self.DATABASE_URL = url
        return self

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "case_sensitive": True}


settings = Settings()
