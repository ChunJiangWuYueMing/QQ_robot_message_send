from __future__ import annotations

from datetime import datetime
from io import BytesIO

from openpyxl import Workbook
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.audit_record import AuditRecord
from app.models.send_log import SendLog
from app.services.stats.service import StatsService


class ExportService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def export_send_logs(self, start_at: datetime | None, end_at: datetime | None) -> tuple[bytes, str]:
        stmt = select(SendLog).options(selectinload(SendLog.recipient)).order_by(SendLog.executed_at.desc())
        if start_at is not None:
            stmt = stmt.where(SendLog.executed_at >= start_at)
        if end_at is not None:
            stmt = stmt.where(SendLog.executed_at <= end_at)

        logs = list(self.db.scalars(stmt))
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "send_logs"
        sheet.append(
            [
                "log_id",
                "task_id",
                "recipient_id",
                "contact_id",
                "executed_at",
                "status",
                "duration_ms",
                "error_message",
                "attempt_no",
            ]
        )

        for log in logs:
            sheet.append(
                [
                    log.id,
                    log.task_id,
                    log.recipient_id,
                    log.contact_id,
                    log.executed_at.isoformat(sep=" "),
                    log.status,
                    log.duration_ms,
                    log.error_message or "",
                    log.attempt_no,
                ]
            )

        return _workbook_to_bytes(workbook), "send_logs.xlsx"

    def export_stats(self, start_at: datetime | None, end_at: datetime | None) -> tuple[bytes, str]:
        overview = StatsService(self.db).get_overview(start_at=start_at, end_at=end_at)
        workbook = Workbook()

        summary = workbook.active
        summary.title = "summary"
        summary.append(["metric", "value"])
        summary.append(["total_tasks", overview.total_tasks])
        summary.append(["total_logs", overview.total_logs])
        summary.append(["success_rate", overview.success_rate])
        summary.append(["reached_contact_count", overview.reached_contact_count])
        summary.append(["enabled_contact_count", overview.enabled_contact_count])

        status_sheet = workbook.create_sheet("task_status")
        status_sheet.append(["status", "count"])
        for key, value in overview.task_status_counts.items():
            status_sheet.append([key, value])

        audit_sheet = workbook.create_sheet("audit_status")
        audit_sheet.append(["status", "count"])
        for key, value in overview.audit_status_counts.items():
            audit_sheet.append([key, value])

        failure_sheet = workbook.create_sheet("failures")
        failure_sheet.append(["reason", "count"])
        for item in overview.failure_reasons:
            failure_sheet.append([item.reason, item.count])

        return _workbook_to_bytes(workbook), "stats_overview.xlsx"

    def export_audit_records(self, start_at: datetime | None, end_at: datetime | None) -> tuple[bytes, str]:
        stmt = select(AuditRecord).order_by(AuditRecord.created_at.desc())
        if start_at is not None:
            stmt = stmt.where(AuditRecord.created_at >= start_at)
        if end_at is not None:
            stmt = stmt.where(AuditRecord.created_at <= end_at)

        records = list(self.db.scalars(stmt))
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "audit_records"
        sheet.append(
            [
                "record_id",
                "task_id",
                "action",
                "auditor",
                "comment",
                "created_at",
            ]
        )
        for record in records:
            sheet.append(
                [
                    record.id,
                    record.task_id,
                    record.action,
                    record.auditor,
                    record.comment or "",
                    record.created_at.isoformat(sep=" "),
                ]
            )

        return _workbook_to_bytes(workbook), "audit_records.xlsx"


def _workbook_to_bytes(workbook: Workbook) -> bytes:
    if workbook is None:
        raise RuntimeError("Workbook generation failed")
    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return buffer.read()
