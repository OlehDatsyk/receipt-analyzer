"""Centralized application configuration.

All configuration is loaded from environment variables (optionally via a
``.env`` file in the project root). This keeps secrets out of source code
and follows the twelve-factor app methodology.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings.

    Field names map to environment variables of the same name, case
    insensitively (e.g. ``openai_api_key`` <- ``OPENAI_API_KEY``).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- OpenAI ---
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # --- Application ---
    app_env: str = "development"
    log_level: str = "INFO"

    # --- Storage ---
    database_path: str = "receipts.db"

    # --- Upload limits ---
    max_upload_size_mb: int = 10

    # --- Web server ---
    host: str = "127.0.0.1"
    port: int = 8000
    cors_origins: str = "*"


@lru_cache
def get_settings() -> Settings:
    """Return a cached, process-wide ``Settings`` instance.

    Using ``lru_cache`` ensures the ``.env`` file and environment are only
    parsed once, and the same settings object is shared across the app.
    """

    return Settings()
