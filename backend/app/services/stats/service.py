from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.contact import Contact
from app.models.send_log import SendLog
from app.models.send_task import SendTask
from app.schemas.stats import FailureReasonItem, StatsOverviewResponse


class StatsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_overview(
        self,
        start_at: datetime | None = None,
        end_at: datetime | None = None,
    ) -> StatsOverviewResponse:
        total_tasks = self.db.scalar(select(func.count()).select_from(SendTask)) or 0

        log_filters = []
        if start_at is not None:
            log_filters.append(SendLog.executed_at >= start_at)
        if end_at is not None:
            log_filters.append(SendLog.executed_at <= end_at)

        total_logs = self.db.scalar(select(func.count()).select_from(SendLog).where(*log_filters)) or 0
        success_logs = self.db.scalar(
            select(func.count()).select_from(SendLog).where(*log_filters, SendLog.status == "success")
        ) or 0
        success_rate = round((success_logs / total_logs) * 100, 2) if total_logs else 0.0

        task_status_counts = {
            status or "unknown": count
            for status, count in self.db.execute(
                select(SendTask.task_status, func.count()).group_by(SendTask.task_status)
            ).all()
        }
        audit_status_counts = {
            status or "unknown": count
            for status, count in self.db.execute(
                select(SendTask.audit_status, func.count()).group_by(SendTask.audit_status)
            ).all()
        }
        failure_reasons = [
            FailureReasonItem(reason=reason or "unknown", count=count)
            for reason, count in self.db.execute(
                select(SendLog.error_message, func.count())
                .where(*log_filters, SendLog.status == "failed")
                .group_by(SendLog.error_message)
                .order_by(func.count().desc())
                .limit(10)
            ).all()
        ]

        reached_contact_count = self.db.scalar(
            select(func.count(func.distinct(SendLog.contact_id))).where(*log_filters)
        ) or 0
        enabled_contact_count = self.db.scalar(
            select(func.count()).select_from(Contact).where(Contact.enabled.is_(True))
        ) or 0

        return StatsOverviewResponse(
            total_tasks=total_tasks,
            total_logs=total_logs,
            success_rate=success_rate,
            task_status_counts=task_status_counts,
            audit_status_counts=audit_status_counts,
            failure_reasons=failure_reasons,
            reached_contact_count=reached_contact_count,
            enabled_contact_count=enabled_contact_count,
        )
