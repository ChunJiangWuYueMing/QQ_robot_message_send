from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.models.enums import LogStatus
from app.schemas.common import ORMBaseModel


class SendLogRead(ORMBaseModel):
    id: str
    task_id: str
    recipient_id: str
    contact_id: str
    executed_at: datetime
    duration_ms: int
    status: LogStatus
    error_message: str | None
    evidence_path: str | None
    verification_payload: dict
    attempt_no: int


class SendLogListResponse(BaseModel):
    items: list[SendLogRead]
    total: int
    page: int
    page_size: int
