"""Runtime settings, read from MEMENTO_* environment variables (or a local .env)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MEMENTO_", env_file=".env", extra="ignore")

    database_url: str
    password_hash: str
    secret_key: str
    tz: str = "Europe/Paris"
    cookie_secure: bool = False
    session_days: int = 30
    static_dir: Path | None = None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
