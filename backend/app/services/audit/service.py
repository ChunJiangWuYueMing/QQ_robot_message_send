from __future__ import annotations

from app.models.audit_record import AuditRecord
from app.models.enums import AuditAction
from app.models.send_task import SendTask


class AuditService:
    @staticmethod
    def build_record(
        task: SendTask,
        action: AuditAction,
        auditor: str,
        comment: str | None,
        before_snapshot: dict,
        after_snapshot: dict,
    ) -> AuditRecord:
        return AuditRecord(
            task=task,
            action=action,
            auditor=auditor,
            comment=comment,
            before_snapshot=before_snapshot,
            after_snapshot=after_snapshot,
        )
