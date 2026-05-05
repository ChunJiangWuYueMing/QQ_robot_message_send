from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ParseInputType, ParseStatus


class DraftRecipient(BaseModel):
    qq_nickname: str | None = None
    remark_name: str | None = None
    unique_code: str | None = None


class ParsedDraft(BaseModel):
    title: str
    message_content: str
    planned_at: datetime | None = None
    recipients: list[DraftRecipient] = Field(default_factory=list)
    risk_flags: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ParseTextRequest(BaseModel):
    text: str = Field(min_length=1)
    created_by: str = "system"


class ProviderTraceItem(BaseModel):
    provider: str
    status: str
    model: str | None = None
    timeout_seconds: int | None = None
    error_message: str | None = None
    fallback_provider: str | None = None
    metadata: dict = Field(default_factory=dict)


class ParseProviderTrace(BaseModel):
    ocr: ProviderTraceItem | None = None
    llm: ProviderTraceItem | None = None
    used_fallback: bool = False


class ParseTextResponse(BaseModel):
    parse_request_id: str
    input_type: ParseInputType
    status: ParseStatus
    confidence_score: float
    needs_attention: bool
    draft: ParsedDraft
    provider_trace: ParseProviderTrace


class ParseImageResponse(ParseTextResponse):
    filename: str
