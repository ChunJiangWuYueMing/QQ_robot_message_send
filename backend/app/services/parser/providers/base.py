from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


class ProviderExecutionError(RuntimeError):
    """Raised when a configured provider fails during execution."""


@dataclass(slots=True)
class ProviderTrace:
    provider: str
    status: str
    model: str | None = None
    timeout_seconds: int | None = None
    error_message: str | None = None
    fallback_provider: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "status": self.status,
            "model": self.model,
            "timeout_seconds": self.timeout_seconds,
            "error_message": self.error_message,
            "fallback_provider": self.fallback_provider,
            "metadata": self.metadata,
        }


@dataclass(slots=True)
class OCRProviderResult:
    text: str
    raw_response: str | None
    trace: ProviderTrace


@dataclass(slots=True)
class LLMProviderResult:
    payload: dict[str, Any]
    raw_response: str | None
    trace: ProviderTrace


class OCRProvider(ABC):
    @abstractmethod
    def extract_text(self, filename: str, raw_bytes: bytes) -> OCRProviderResult:
        raise NotImplementedError


class LLMProvider(ABC):
    @abstractmethod
    def extract_structured_payload(self, text: str, source_name: str | None = None) -> LLMProviderResult:
        raise NotImplementedError
