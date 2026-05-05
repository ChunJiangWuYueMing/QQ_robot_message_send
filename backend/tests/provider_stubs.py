from __future__ import annotations

from app.services.parser.providers.base import (
    LLMProvider,
    LLMProviderResult,
    OCRProvider,
    OCRProviderResult,
    ProviderExecutionError,
    ProviderTrace,
)


class SuccessfulOCRProvider(OCRProvider):
    def extract_text(self, filename: str, raw_bytes: bytes) -> OCRProviderResult:
        text = raw_bytes.decode("utf-8", errors="ignore").strip() or f"ocr:{filename}"
        return OCRProviderResult(
            text=text,
            raw_response=text,
            trace=ProviderTrace(provider="test_ocr", status="success"),
        )


class SuccessfulLLMProvider(LLMProvider):
    def extract_structured_payload(self, text: str, source_name: str | None = None) -> LLMProviderResult:
        return LLMProviderResult(
            payload={
                "title": "stubbed-title",
                "message_content": text,
                "planned_at": None,
                "recipients": [{"qq_nickname": "测试对象"}],
                "risk_flags": [],
                "warnings": [],
            },
            raw_response='{"ok":true}',
            trace=ProviderTrace(provider="test_llm", status="success", model="test-model"),
        )


class FailingLLMProvider(LLMProvider):
    def extract_structured_payload(self, text: str, source_name: str | None = None) -> LLMProviderResult:
        raise ProviderExecutionError("intentional test failure")


def create_successful_ocr_provider():
    return SuccessfulOCRProvider()


def create_successful_llm_provider():
    return SuccessfulLLMProvider()


def create_failing_llm_provider():
    return FailingLLMProvider()
