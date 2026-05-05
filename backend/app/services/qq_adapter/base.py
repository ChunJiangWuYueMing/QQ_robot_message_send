from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from importlib import import_module
from typing import Any

from app.core.config import get_settings
from app.models.system_config import SystemConfig


@dataclass(slots=True)
class QQSendPayload:
    recipient_name: str
    message_content: str
    attachment_path: str | None = None


@dataclass(slots=True)
class QQSendResult:
    success: bool
    detail: str
    evidence_path: str | None = None
    verification_payload: dict = field(default_factory=dict)


class QQAdapter(ABC):
    @abstractmethod
    def probe(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def send_message(self, payload: QQSendPayload) -> QQSendResult:
        raise NotImplementedError


class StubQQAdapter(QQAdapter):
    def __init__(self, detail: str | None = None) -> None:
        self.detail = detail or (
            "QQ adapter not configured. This backend only defines the adapter contract; "
            "desktop automation is owned by 执行者B."
        )

    def probe(self) -> bool:
        return False

    def send_message(self, payload: QQSendPayload) -> QQSendResult:
        return QQSendResult(
            success=False,
            detail=self.detail,
            verification_payload={"recipient_name": payload.recipient_name},
        )


def get_qq_adapter(db=None) -> QQAdapter:
    settings = get_settings()
    backend = settings.qq_adapter_backend
    import_path = settings.qq_adapter_import_path

    if db is not None:
        backend = _read_runtime_value(db, "automation_mode", backend)
        import_path = _read_runtime_value(db, "qq_adapter_import_path", import_path)

    if backend == "stub":
        return StubQQAdapter()
    if backend != "desktop_automation":
        return StubQQAdapter(detail=f"Unsupported QQ adapter backend: {backend}")

    try:
        adapter_factory = _import_object(import_path)
        adapter = adapter_factory() if callable(adapter_factory) else adapter_factory
        if isinstance(adapter, type):
            adapter = adapter()
        if not hasattr(adapter, "probe") or not hasattr(adapter, "send_message"):
            raise TypeError("Loaded adapter does not implement probe/send_message")
        return adapter
    except Exception as exc:  # pragma: no cover - failure path tested by behavior
        return StubQQAdapter(detail=f"desktop_automation adapter unavailable: {exc}")


def _import_object(import_path: str) -> Any:
    module_name, attr_name = import_path.split(":", 1)
    module = import_module(module_name)
    return getattr(module, attr_name)


def _read_runtime_value(db, key: str, default):
    row = db.query(SystemConfig).filter(SystemConfig.config_key == key).one_or_none()
    if row is None:
        return default
    if row.value_type == "bool":
        return row.config_value.lower() == "true"
    return row.config_value or default
