from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.models.enums import AuditAction
from app.schemas.common import ORMBaseModel


class AuditRecordRead(ORMBaseModel):
    id: str
    task_id: str
    action: AuditAction
    auditor: str
    comment: str | None
    before_snapshot: dict
    after_snapshot: dict
    created_at: datetime
