from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, conlist

from app.models.enums import AuditStatus, ExecutionPolicy, RecipientStatus, TaskSource, TaskStatus
from app.schemas.common import ORMBaseModel


class TaskRecipientInput(BaseModel):
    contact_id: str | None = None
    qq_nickname: str | None = None
    remark_name: str | None = None
    unique_code: str | None = None
    group_tag: str | None = None


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=256)
    message_content: str = Field(min_length=1)
    planned_at: datetime
    recipients: conlist(TaskRecipientInput, min_items=1) = Field(default_factory=list)
    attachment_path: str | None = None
    execution_policy: ExecutionPolicy = ExecutionPolicy.ONCE
    source: TaskSource = TaskSource.MANUAL
    template_id: str | None = None
    parse_request_id: str | None = None
    notes: str | None = None
    audit_required: bool = True
    risk_flags: list[str] = Field(default_factory=list)
    created_by: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=256)
    message_content: str | None = Field(default=None, min_length=1)
    planned_at: datetime | None = None
    recipients: list[TaskRecipientInput] | None = None
    attachment_path: str | None = None
    execution_policy: ExecutionPolicy | None = None
    notes: str | None = None
    risk_flags: list[str] | None = None
    updated_by: str = "system"
    comment: str | None = None


class SubmitAuditRequest(BaseModel):
    auditor: str = "system"
    comment: str | None = None


class ApproveTaskRequest(BaseModel):
    auditor: str = "system"
    comment: str | None = None


class RejectTaskRequest(BaseModel):
    auditor: str = "system"
    reason: str | None = None


class RetryTaskRequest(BaseModel):
    operator: str = "system"
    execute_now: bool = False
    planned_at: datetime | None = None


class TaskRecipientRead(ORMBaseModel):
    id: str
    contact_id: str
    recipient_name_snapshot: str
    status: RecipientStatus
    last_attempt_at: datetime | None
    last_error: str | None


class TaskRead(ORMBaseModel):
    id: str
    title: str
    message_content: str
    attachment_path: str | None
    planned_at: datetime
    task_status: TaskStatus
    audit_status: AuditStatus
    source: TaskSource
    execution_policy: ExecutionPolicy
    retry_count: int
    max_retry_count: int
    created_by: str
    audit_required: bool
    risk_flags: list[str]
    notes: str | None
    last_error: str | None
    approved_at: datetime | None
    executed_at: datetime | None
    created_at: datetime
    updated_at: datetime
    recipients: list[TaskRecipientRead]


class TaskListResponse(BaseModel):
    items: list[TaskRead]
    total: int
    page: int
    page_size: int
