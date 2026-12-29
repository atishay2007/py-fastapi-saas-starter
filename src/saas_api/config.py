"""Environment-driven settings for py-fastapi-saas-starter."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings prefixed with SAAS_."""

    model_config = SettingsConfigDict(
        env_prefix="SAAS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = Field(
        default="sqlite:///./saas_dev.db",
        description="SQLAlchemy DB URL (PostgreSQL in prod, SQLite for local dev).",
    )
    jwt_secret_key: str = Field(
        default="dev-only-change-me-in-production-32bytes!",
        min_length=16,
    )
    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30, ge=1)
    refresh_token_expire_minutes: int = Field(default=60 * 24 * 7, ge=5)
    rate_limit_requests: int = Field(default=100, ge=1)
    rate_limit_window_seconds: int = Field(default=60, ge=1)
    log_level: str = Field(default="INFO")
