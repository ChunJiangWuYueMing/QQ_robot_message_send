from __future__ import annotations

from functools import lru_cache

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    app_name: str = "QQ Message Scheduler Backend"
    api_prefix: str = "/api"
    debug: bool = False

    database_url: str = "sqlite+pysqlite:///./backend/app.db"
    secret_key: str = "change-me"
    auth_enabled: bool = True
    access_username: str = "admin"
    access_password: str = "admin"

    scheduler_timezone: str = "Asia/Shanghai"
    scheduler_enabled: bool = True
    qq_adapter_backend: str = "stub"
    qq_adapter_import_path: str = "automation.qq_client_probe.adapter:create_adapter"

    llm_api_base: str | None = None
    llm_api_key: str | None = None
    llm_model: str | None = None
    ocr_provider: str | None = None
    llm_backend_path: str | None = None
    ocr_backend_path: str | None = None
    request_timeout_seconds: int = 15

    default_created_by: str = "system"
    max_retry_count: int = 3
    focus_review_threshold: float = 0.7
    safety_double_check: bool = True
    command_prefix: str = "/qqbot"
    command_whitelist: str = ""
    nightly_quiet_hours_start: int = Field(default=23, ge=0, le=23)
    nightly_quiet_hours_end: int = Field(default=7, ge=0, le=23)

    class Config:
        env_file = ".env"
        env_prefix = "QQ_SCHEDULER_"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
