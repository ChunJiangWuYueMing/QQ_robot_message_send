from __future__ import annotations

import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.system_config import SystemConfig
from app.schemas.system_settings import QuietHoursConfig, SystemSettingsRead, SystemSettingsUpdate


class SystemSettingsService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.defaults = get_settings()

    def get_settings(self) -> SystemSettingsRead:
        values = self._load_values()
        return SystemSettingsRead(
            llm_api_base=values["llm_api_base"],
            llm_model=values["llm_model"],
            ocr_provider=values["ocr_provider"],
            automation_mode=values["automation_mode"],
            qq_adapter_import_path=values["qq_adapter_import_path"],
            safety_double_check=values["safety_double_check"],
            quiet_hours=QuietHoursConfig(**values["quiet_hours"]),
            command_whitelist=values["command_whitelist"],
            command_prefix=values["command_prefix"],
        )

    def update_settings(self, payload: SystemSettingsUpdate) -> SystemSettingsRead:
        current = self._load_values()
        updates = payload.dict(exclude_unset=True)

        for key, value in updates.items():
            if key == "quiet_hours":
                current[key] = value if isinstance(value, dict) else value.dict()
            else:
                current[key] = value

        for key, value in current.items():
            self._upsert_value(key, value)

        self.db.commit()
        return self.get_settings()

    def _load_values(self) -> dict:
        rows = list(self.db.scalars(select(SystemConfig)))
        row_map = {row.config_key: row for row in rows}
        defaults = {
            "llm_api_base": self.defaults.llm_api_base,
            "llm_model": self.defaults.llm_model,
            "ocr_provider": self.defaults.ocr_provider,
            "automation_mode": self.defaults.qq_adapter_backend,
            "qq_adapter_import_path": self.defaults.qq_adapter_import_path,
            "safety_double_check": self.defaults.safety_double_check,
            "quiet_hours": {
                "start": self.defaults.nightly_quiet_hours_start,
                "end": self.defaults.nightly_quiet_hours_end,
            },
            "command_whitelist": [
                item.strip()
                for item in self.defaults.command_whitelist.split(",")
                if item.strip()
            ],
            "command_prefix": self.defaults.command_prefix,
        }

        for key, row in row_map.items():
            defaults[key] = self._decode_value(row.config_value, row.value_type)
        return defaults

    def _upsert_value(self, key: str, value) -> None:
        row = self.db.scalar(select(SystemConfig).where(SystemConfig.config_key == key))
        encoded, value_type = self._encode_value(value)
        if row is None:
            row = SystemConfig(
                config_key=key,
                config_value=encoded,
                value_type=value_type,
                updated_by="system",
            )
            self.db.add(row)
            return

        row.config_value = encoded
        row.value_type = value_type
        row.updated_by = "system"

    @staticmethod
    def _encode_value(value) -> tuple[str, str]:
        if isinstance(value, bool):
            return ("true" if value else "false", "bool")
        if isinstance(value, (list, dict)):
            return (json.dumps(value, ensure_ascii=False), "json")
        if value is None:
            return ("", "plain")
        return (str(value), "plain")

    @staticmethod
    def _decode_value(value: str, value_type: str):
        if value_type == "bool":
            return value.lower() == "true"
        if value_type == "json":
            return json.loads(value)
        return value or None
