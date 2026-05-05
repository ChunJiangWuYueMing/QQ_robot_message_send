from __future__ import annotations

from pydantic import BaseModel


class FailureReasonItem(BaseModel):
    reason: str
    count: int


class StatsOverviewResponse(BaseModel):
    total_tasks: int
    total_logs: int
    success_rate: float
    task_status_counts: dict[str, int]
    audit_status_counts: dict[str, int]
    failure_reasons: list[FailureReasonItem]
    reached_contact_count: int
    enabled_contact_count: int
