from __future__ import annotations

from importlib import import_module
import re
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.enums import ParseInputType, ParseStatus
from app.models.parse_request import ParseRequest
from app.models.system_config import SystemConfig
from app.schemas.parse import (
    DraftRecipient,
    ParseImageResponse,
    ParseProviderTrace,
    ParsedDraft,
    ParseTextRequest,
    ParseTextResponse,
    ProviderTraceItem,
)
from app.services.parser.providers.base import (
    LLMProvider,
    OCRProvider,
    ProviderExecutionError,
    ProviderTrace,
)
from app.services.parser.providers.llm import OpenAICompatibleLLMProvider, StubLLMProvider
from app.services.parser.providers.ocr import RawTextOCRProvider, StubOCRProvider


class ParserService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    def parse_text(self, payload: ParseTextRequest) -> ParseTextResponse:
        llm_result = self._run_llm_extraction(payload.text)
        draft = llm_result["draft"]
        confidence = llm_result["confidence_score"]
        provider_trace = ParseProviderTrace(
            llm=ProviderTraceItem(**llm_result["trace"]),
            used_fallback=llm_result["used_fallback"],
        )
        needs_attention = confidence < self.settings.focus_review_threshold or llm_result["used_fallback"]
        parse_request = ParseRequest(
            input_type=ParseInputType.TEXT,
            source_payload=payload.text,
            structured_result=self._draft_to_json(draft),
            provider_trace=provider_trace.dict(),
            status=ParseStatus.COMPLETED,
            confidence_score=confidence,
            needs_attention=needs_attention,
            created_by=payload.created_by,
            llm_response=llm_result["raw_response"],
        )
        self.db.add(parse_request)
        self.db.commit()
        self.db.refresh(parse_request)
        return ParseTextResponse(
            parse_request_id=parse_request.id,
            input_type=ParseInputType.TEXT,
            status=ParseStatus.COMPLETED,
            confidence_score=confidence,
            needs_attention=needs_attention,
            draft=draft,
            provider_trace=provider_trace,
        )

    async def parse_image(self, file: Any) -> ParseImageResponse:
        raw_bytes = await file.read() if hasattr(file, "read") else b""
        ocr_result = self._run_ocr(file.filename or "uploaded_image", raw_bytes)
        llm_result = self._run_llm_extraction(ocr_result["text"], source_name=file.filename or "uploaded_image")
        draft = llm_result["draft"]
        if ocr_result["warning"]:
            draft.warnings.append(ocr_result["warning"])
        provider_trace = ParseProviderTrace(
            ocr=ProviderTraceItem(**ocr_result["trace"]),
            llm=ProviderTraceItem(**llm_result["trace"]),
            used_fallback=ocr_result["used_fallback"] or llm_result["used_fallback"],
        )
        parse_request = ParseRequest(
            input_type=ParseInputType.IMAGE,
            source_payload=file.filename or "uploaded_image",
            structured_result=self._draft_to_json(draft),
            provider_trace=provider_trace.dict(),
            status=ParseStatus.COMPLETED,
            confidence_score=llm_result["confidence_score"],
            needs_attention=True,
            created_by="system",
            ocr_text=ocr_result["text"],
            llm_response=llm_result["raw_response"],
        )
        self.db.add(parse_request)
        self.db.commit()
        self.db.refresh(parse_request)
        return ParseImageResponse(
            parse_request_id=parse_request.id,
            input_type=ParseInputType.IMAGE,
            status=ParseStatus.COMPLETED,
            confidence_score=llm_result["confidence_score"],
            needs_attention=True,
            draft=draft,
            provider_trace=provider_trace,
            filename=file.filename or "uploaded_image",
        )

    def _build_draft_from_text(self, text: str) -> ParsedDraft:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        title = lines[0][:64] if lines else "Parsed task"
        planned_at = self._extract_datetime(text)
        recipients = self._extract_recipients(text)
        risk_flags = []
        warnings = []

        if planned_at is None:
            warnings.append("No reliable planned time detected.")
            risk_flags.append("missing_time")
        if not recipients:
            warnings.append("No reliable recipient detected.")
            risk_flags.append("missing_recipient")

        return ParsedDraft(
            title=title,
            message_content=text,
            planned_at=planned_at,
            recipients=recipients,
            risk_flags=risk_flags,
            warnings=warnings,
        )

    def _extract_datetime(self, text: str) -> datetime | None:
        match = re.search(r"(20\d{2})[-/](\d{1,2})[-/](\d{1,2})\s+(\d{1,2}):(\d{2})", text)
        if not match:
            return None
        year, month, day, hour, minute = map(int, match.groups())
        try:
            return datetime(year, month, day, hour, minute)
        except ValueError:
            return None

    def _extract_recipients(self, text: str) -> list[DraftRecipient]:
        patterns = [
            r"(?:收件人|联系人|发送给|to)[:：]\s*([^\n,，]+)",
            r"@([^\s]+)",
        ]
        recipients: list[DraftRecipient] = []
        seen: set[str] = set()
        for pattern in patterns:
            for match in re.findall(pattern, text, flags=re.IGNORECASE):
                name = match.strip()
                if name and name not in seen:
                    seen.add(name)
                    recipients.append(DraftRecipient(qq_nickname=name))
        return recipients

    def _run_ocr(self, filename: str, raw_bytes: bytes) -> dict:
        configured_provider = self._system_value("ocr_provider", self.settings.ocr_provider or "stub")
        provider = self._resolve_ocr_provider(configured_provider)
        try:
            result = provider.extract_text(filename, raw_bytes)
            trace = result.trace.to_dict()
            return {
                "text": result.text,
                "raw_response": result.raw_response,
                "trace": trace,
                "used_fallback": trace["status"] != "success",
                "warning": trace["metadata"].get("warning"),
            }
        except ProviderExecutionError as exc:
            fallback = StubOCRProvider().extract_text(filename, raw_bytes)
            trace = ProviderTrace(
                provider=configured_provider,
                status="degraded_fallback",
                error_message=str(exc),
                fallback_provider="stub",
            ).to_dict()
            return {
                "text": fallback.text,
                "raw_response": fallback.raw_response,
                "trace": trace,
                "used_fallback": True,
                "warning": str(exc),
            }

    def _run_llm_extraction(self, text: str, source_name: str | None = None) -> dict:
        configured_provider = self._resolve_llm_provider_name()
        provider = self._resolve_llm_provider()
        try:
            result = provider.extract_structured_payload(text, source_name=source_name)
            draft = self._draft_from_payload(result.payload, text if text.strip() else (source_name or ""))
            confidence = 0.82 if result.trace.status == "success" and draft.recipients else 0.55 if draft.recipients else 0.35
            return {
                "draft": draft,
                "confidence_score": confidence,
                "raw_response": result.raw_response,
                "trace": result.trace.to_dict(),
                "used_fallback": result.trace.status != "success",
            }
        except ProviderExecutionError as exc:
            fallback = StubLLMProvider(self._payload_from_text).extract_structured_payload(text, source_name=source_name)
            draft = self._draft_from_payload(fallback.payload, text if text.strip() else (source_name or ""))
            draft.warnings.append(f"Configured LLM provider failed and degraded to stub: {exc}")
            trace = ProviderTrace(
                provider=configured_provider,
                status="degraded_fallback",
                model=self._system_value("llm_model", self.settings.llm_model),
                timeout_seconds=self._system_value("request_timeout_seconds", self.settings.request_timeout_seconds),
                error_message=str(exc),
                fallback_provider="stub",
            ).to_dict()
            return {
                "draft": draft,
                "confidence_score": 0.45 if draft.recipients else 0.25,
                "raw_response": fallback.raw_response,
                "trace": trace,
                "used_fallback": True,
            }

    def _resolve_ocr_provider(self, configured_provider: str) -> OCRProvider:
        backend_path = self._system_value("ocr_backend_path", self.settings.ocr_backend_path)
        if backend_path:
            loaded = self._load_provider_from_path(backend_path)
            return loaded if hasattr(loaded, "extract_text") else loaded()
        if configured_provider in {"stub", "", None}:
            return StubOCRProvider()
        return RawTextOCRProvider(provider_name=configured_provider)

    def _resolve_llm_provider_name(self) -> str:
        if self._system_value("llm_backend_path", self.settings.llm_backend_path):
            return "custom_import"
        if self._system_value("llm_api_base", self.settings.llm_api_base) and self._system_value(
            "llm_model", self.settings.llm_model
        ):
            return "openai_compatible"
        return "stub"

    def _resolve_llm_provider(self) -> LLMProvider:
        backend_path = self._system_value("llm_backend_path", self.settings.llm_backend_path)
        if backend_path:
            loaded = self._load_provider_from_path(backend_path)
            return loaded if hasattr(loaded, "extract_structured_payload") else loaded()

        llm_api_base = self._system_value("llm_api_base", self.settings.llm_api_base)
        llm_model = self._system_value("llm_model", self.settings.llm_model)
        request_timeout = self._system_value("request_timeout_seconds", self.settings.request_timeout_seconds)
        if llm_api_base and llm_model:
            return OpenAICompatibleLLMProvider(
                builder=self._payload_from_text,
                base_url=llm_api_base,
                model=llm_model,
                api_key=self.settings.llm_api_key,
                timeout_seconds=int(request_timeout),
            )
        return StubLLMProvider(self._payload_from_text)

    def _payload_from_text(self, text: str) -> dict:
        draft = self._build_draft_from_text(text)
        return draft.dict()

    def _draft_from_payload(self, payload: dict, fallback_text: str) -> ParsedDraft:
        merged = {
            "title": payload.get("title") or "Parsed task",
            "message_content": payload.get("message_content") or fallback_text,
            "planned_at": payload.get("planned_at"),
            "recipients": payload.get("recipients") or [],
            "risk_flags": payload.get("risk_flags") or [],
            "warnings": payload.get("warnings") or [],
        }
        return ParsedDraft(**merged)

    def _draft_to_json(self, draft: ParsedDraft) -> dict:
        data = draft.dict()
        if data.get("planned_at") is not None:
            data["planned_at"] = data["planned_at"].isoformat()
        return data

    def _load_provider_from_path(self, import_path: str):
        module_name, attr_name = import_path.split(":", 1)
        module = import_module(module_name)
        provider = getattr(module, attr_name)
        return provider() if callable(provider) else provider

    def _system_value(self, key: str, default):
        if not hasattr(self.db, "query"):
            return default
        row = self.db.query(SystemConfig).filter(SystemConfig.config_key == key).one_or_none()
        if row is None:
            return default
        if row.value_type == "bool":
            return row.config_value.lower() == "true"
        if row.value_type == "json":
            import json

            return json.loads(row.config_value)
        if key == "request_timeout_seconds":
            try:
                return int(row.config_value)
            except Exception:
                return default
        return row.config_value or default
