from __future__ import annotations

from pydantic import BaseModel, Field


class QuietHoursConfig(BaseModel):
    start: int = Field(ge=0, le=23)
    end: int = Field(ge=0, le=23)


class SystemSettingsRead(BaseModel):
    llm_api_base: str | None = None
    llm_model: str | None = None
    ocr_provider: str | None = None
    automation_mode: str = "stub"
    qq_adapter_import_path: str | None = None
    safety_double_check: bool = True
    quiet_hours: QuietHoursConfig
    command_whitelist: list[str] = Field(default_factory=list)
    command_prefix: str = "/qqbot"


class SystemSettingsUpdate(BaseModel):
    llm_api_base: str | None = None
    llm_model: str | None = None
    ocr_provider: str | None = None
    automation_mode: str | None = None
    qq_adapter_import_path: str | None = None
    safety_double_check: bool | None = None
    quiet_hours: QuietHoursConfig | None = None
    command_whitelist: list[str] | None = None
    command_prefix: str | None = None
