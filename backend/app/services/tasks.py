from __future__ import annotations

from datetime import datetime
from http import HTTPStatus
from time import perf_counter

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.exceptions import DomainError
from app.models.audit_record import AuditRecord
from app.models.contact import Contact
from app.models.enums import (
    AuditAction,
    AuditStatus,
    LogStatus,
    RecipientStatus,
    TaskSource,
    TaskStatus,
)
from app.models.send_log import SendLog
from app.models.send_task import SendTask, SendTaskRecipient
from app.schemas.log import SendLogListResponse, SendLogRead
from app.schemas.task import (
    ApproveTaskRequest,
    RejectTaskRequest,
    RetryTaskRequest,
    SubmitAuditRequest,
    TaskCreate,
    TaskListResponse,
    TaskRead,
    TaskUpdate,
)
from app.services.audit.service import AuditService
from app.services.qq_adapter.base import QQSendPayload, get_qq_adapter
from app.services.scheduler.service import get_task_scheduler


class TaskService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()
        self.scheduler = get_task_scheduler()
        self.qq_adapter = get_qq_adapter()

    def create_task(self, payload: TaskCreate) -> TaskRead:
        if payload.source in {TaskSource.PARSED_TEXT, TaskSource.PARSED_IMAGE} and not payload.audit_required:
            raise DomainError("Parsed tasks must require manual audit before execution.")

        task = SendTask(
            title=payload.title,
            message_content=payload.message_content,
            attachment_path=payload.attachment_path,
            planned_at=payload.planned_at,
            source=payload.source,
            execution_policy=payload.execution_policy,
            template_id=payload.template_id,
            parse_request_id=payload.parse_request_id,
            notes=payload.notes,
            audit_required=payload.audit_required,
            risk_flags=payload.risk_flags,
            created_by=payload.created_by or self.settings.default_created_by,
            max_retry_count=self.settings.max_retry_count,
            task_status=TaskStatus.DRAFT if payload.audit_required else TaskStatus.SCHEDULED,
            audit_status=AuditStatus.NOT_SUBMITTED if payload.audit_required else AuditStatus.WAIVED,
        )
        self.db.add(task)
        self.db.flush()

        for recipient_payload in payload.recipients:
            contact = self._resolve_contact(recipient_payload)
            snapshot_name = contact.remark_name or contact.qq_nickname
            task.recipients.append(
                SendTaskRecipient(
                    contact_id=contact.id,
                    recipient_name_snapshot=snapshot_name,
                )
            )

        self.db.commit()
        self.db.refresh(task)

        if not task.audit_required:
            self.scheduler.schedule_task(task.id, task.planned_at)

        return self._to_task_read(task.id)

    def list_tasks(
        self,
        page: int,
        page_size: int,
        task_status: str | None,
        audit_status: str | None,
        start_at: datetime | None,
        end_at: datetime | None,
    ) -> TaskListResponse:
        stmt = (
            select(SendTask)
            .options(selectinload(SendTask.recipients))
            .order_by(SendTask.planned_at.desc())
        )
        if task_status:
            stmt = stmt.where(SendTask.task_status == task_status)
        if audit_status:
            stmt = stmt.where(SendTask.audit_status == audit_status)
        if start_at:
            stmt = stmt.where(SendTask.planned_at >= start_at)
        if end_at:
            stmt = stmt.where(SendTask.planned_at <= end_at)

        tasks = list(self.db.scalars(stmt))
        total = len(tasks)
        start = (page - 1) * page_size
        end = start + page_size
        items = [TaskRead.from_orm(task) for task in tasks[start:end]]
        return TaskListResponse(items=items, total=total, page=page, page_size=page_size)

    def update_task(self, task_id: str, payload: TaskUpdate) -> TaskRead:
        task = self._get_task(task_id)
        if task.task_status in {TaskStatus.RUNNING, TaskStatus.SUCCEEDED}:
            raise DomainError("Running or succeeded tasks cannot be edited.", HTTPStatus.CONFLICT)

        before = self._task_snapshot(task)
        core_changed = False
        for field in ("title", "message_content", "planned_at", "attachment_path", "execution_policy", "notes"):
            value = getattr(payload, field)
            if value is not None and value != getattr(task, field):
                setattr(task, field, value)
                if field in {"title", "message_content", "planned_at", "attachment_path"}:
                    core_changed = True

        if payload.risk_flags is not None:
            task.risk_flags = payload.risk_flags
            core_changed = True

        if payload.recipients is not None:
            if not payload.recipients:
                raise DomainError("Task must keep at least one recipient.")
            task.recipients.clear()
            self.db.flush()
            for recipient_payload in payload.recipients:
                contact = self._resolve_contact(recipient_payload)
                task.recipients.append(
                    SendTaskRecipient(
                        contact_id=contact.id,
                        recipient_name_snapshot=contact.remark_name or contact.qq_nickname,
                    )
                )
            core_changed = True

        if task.audit_required and core_changed:
            task.audit_status = AuditStatus.PENDING
            task.task_status = TaskStatus.PENDING_AUDIT
            self.scheduler.remove_task(task.id)
        elif task.task_status == TaskStatus.SCHEDULED:
            self.scheduler.schedule_task(task.id, task.planned_at)

        task.audit_records.append(
            AuditService.build_record(
                task=task,
                action=AuditAction.UPDATE,
                auditor=payload.updated_by,
                comment=payload.comment,
                before_snapshot=before,
                after_snapshot=self._task_snapshot(task),
            )
        )
        self.db.commit()
        return self._to_task_read(task.id)

    def submit_audit(self, task_id: str, payload: SubmitAuditRequest) -> TaskRead:
        task = self._get_task(task_id)
        if not task.audit_required:
            raise DomainError("This task does not require audit.")
        if task.task_status != TaskStatus.DRAFT:
            raise DomainError("Only draft tasks can be submitted for audit.")

        before = self._task_snapshot(task)
        task.task_status = TaskStatus.PENDING_AUDIT
        task.audit_status = AuditStatus.PENDING
        task.audit_records.append(
            AuditService.build_record(
                task=task,
                action=AuditAction.SUBMIT,
                auditor=payload.auditor,
                comment=payload.comment,
                before_snapshot=before,
                after_snapshot=self._task_snapshot(task),
            )
        )
        self.db.commit()
        return self._to_task_read(task.id)

    def approve_task(self, task_id: str, payload: ApproveTaskRequest) -> TaskRead:
        task = self._get_task(task_id)
        if task.audit_status not in {AuditStatus.PENDING, AuditStatus.NOT_SUBMITTED}:
            raise DomainError("Only pending tasks can be approved.")

        before = self._task_snapshot(task)
        task.audit_status = AuditStatus.APPROVED
        task.task_status = TaskStatus.SCHEDULED
        task.approved_at = datetime.now()
        task.audit_records.append(
            AuditService.build_record(
                task=task,
                action=AuditAction.APPROVE,
                auditor=payload.auditor,
                comment=payload.comment,
                before_snapshot=before,
                after_snapshot=self._task_snapshot(task),
            )
        )
        self.db.commit()
        self.scheduler.schedule_task(task.id, task.planned_at)
        return self._to_task_read(task.id)

    def reject_task(self, task_id: str, payload: RejectTaskRequest) -> TaskRead:
        task = self._get_task(task_id)
        before = self._task_snapshot(task)
        task.audit_status = AuditStatus.REJECTED
        task.task_status = TaskStatus.REJECTED
        task.last_error = payload.reason
        task.audit_records.append(
            AuditService.build_record(
                task=task,
                action=AuditAction.REJECT,
                auditor=payload.auditor,
                comment=payload.reason,
                before_snapshot=before,
                after_snapshot=self._task_snapshot(task),
            )
        )
        self.db.commit()
        self.scheduler.remove_task(task.id)
        return self._to_task_read(task.id)

    def execute_task(self, task_id: str, operator: str) -> TaskRead:
        task = self._get_task(task_id)
        if task.audit_status not in {AuditStatus.APPROVED, AuditStatus.WAIVED}:
            raise DomainError("Task is not approved for execution.", HTTPStatus.CONFLICT)

        task.task_status = TaskStatus.RUNNING
        self.db.flush()
        self.scheduler.remove_task(task.id)

        overall_success = True
        for recipient in task.recipients:
            started = perf_counter()
            recipient.status = RecipientStatus.RUNNING
            recipient.last_attempt_at = datetime.now()

            result = self.qq_adapter.send_message(
                QQSendPayload(
                    recipient_name=recipient.recipient_name_snapshot,
                    message_content=task.message_content,
                    attachment_path=task.attachment_path,
                )
            )
            duration_ms = int((perf_counter() - started) * 1000)
            if result.success:
                recipient.status = RecipientStatus.SUCCEEDED
                error_message = None
                log_status = LogStatus.SUCCESS
            else:
                overall_success = False
                recipient.status = RecipientStatus.FAILED
                recipient.last_error = result.detail
                error_message = result.detail
                log_status = LogStatus.FAILED

            self.db.add(
                SendLog(
                    task_id=task.id,
                    recipient_id=recipient.id,
                    contact_id=recipient.contact_id,
                    executed_at=datetime.now(),
                    duration_ms=duration_ms,
                    status=log_status,
                    error_message=error_message,
                    evidence_path=result.evidence_path,
                    verification_payload={
                        **result.verification_payload,
                        "operator": operator,
                    },
                    attempt_no=task.retry_count + 1,
                )
            )

        task.executed_at = datetime.now()
        task.task_status = TaskStatus.SUCCEEDED if overall_success else TaskStatus.FAILED
        task.last_error = None if overall_success else "One or more recipients failed."
        if not overall_success:
            task.retry_count += 1
        self.db.commit()
        return self._to_task_read(task.id)

    def cancel_task(self, task_id: str, operator: str) -> TaskRead:
        task = self._get_task(task_id)
        if task.task_status in {TaskStatus.RUNNING, TaskStatus.SUCCEEDED}:
            raise DomainError("Running or succeeded tasks cannot be cancelled.", HTTPStatus.CONFLICT)

        before = self._task_snapshot(task)
        task.task_status = TaskStatus.CANCELLED
        for recipient in task.recipients:
            if recipient.status == RecipientStatus.PENDING:
                recipient.status = RecipientStatus.CANCELLED
        self.scheduler.remove_task(task.id)
        task.audit_records.append(
            AuditService.build_record(
                task=task,
                action=AuditAction.CANCEL,
                auditor=operator,
                comment="Task cancelled",
                before_snapshot=before,
                after_snapshot=self._task_snapshot(task),
            )
        )
        self.db.commit()
        return self._to_task_read(task.id)

    def retry_task(self, task_id: str, payload: RetryTaskRequest) -> TaskRead:
        task = self._get_task(task_id)
        if task.task_status != TaskStatus.FAILED:
            raise DomainError("Only failed tasks can be retried.", HTTPStatus.CONFLICT)
        if task.retry_count >= task.max_retry_count:
            raise DomainError("Retry limit reached.", HTTPStatus.CONFLICT)

        before = self._task_snapshot(task)
        task.last_error = None
        for recipient in task.recipients:
            recipient.status = RecipientStatus.PENDING
            recipient.last_error = None

        task.audit_records.append(
            AuditService.build_record(
                task=task,
                action=AuditAction.RETRY,
                auditor=payload.operator,
                comment="Task retry requested",
                before_snapshot=before,
                after_snapshot=self._task_snapshot(task),
            )
        )

        if payload.execute_now:
            self.db.commit()
            return self.execute_task(task_id=task_id, operator=payload.operator)

        task.task_status = TaskStatus.SCHEDULED
        task.planned_at = payload.planned_at or datetime.now()
        self.db.commit()
        self.scheduler.schedule_task(task.id, task.planned_at)
        return self._to_task_read(task.id)

    def list_logs(
        self,
        page: int,
        page_size: int,
        status: str | None,
        contact_id: str | None,
        start_at: datetime | None,
        end_at: datetime | None,
    ) -> SendLogListResponse:
        stmt = select(SendLog).order_by(SendLog.executed_at.desc())
        if status:
            stmt = stmt.where(SendLog.status == status)
        if contact_id:
            stmt = stmt.where(SendLog.contact_id == contact_id)
        if start_at:
            stmt = stmt.where(SendLog.executed_at >= start_at)
        if end_at:
            stmt = stmt.where(SendLog.executed_at <= end_at)

        logs = list(self.db.scalars(stmt))
        total = len(logs)
        start = (page - 1) * page_size
        end = start + page_size
        items = [SendLogRead.from_orm(log) for log in logs[start:end]]
        return SendLogListResponse(items=items, total=total, page=page, page_size=page_size)

    def restore_schedules(self) -> None:
        stmt = select(SendTask).where(
            SendTask.task_status == TaskStatus.SCHEDULED,
            SendTask.audit_status.in_([AuditStatus.APPROVED, AuditStatus.WAIVED]),
        )
        for task in self.db.scalars(stmt):
            if task.planned_at >= datetime.now():
                self.scheduler.schedule_task(task.id, task.planned_at)

    def _resolve_contact(self, payload) -> Contact:
        if payload.contact_id:
            contact = self.db.get(Contact, payload.contact_id)
            if contact is None:
                raise DomainError(f"Contact {payload.contact_id} not found.", HTTPStatus.NOT_FOUND)
            return contact

        if not payload.qq_nickname and not payload.remark_name:
            raise DomainError("Recipient requires either contact_id or qq_nickname/remark_name.")

        query = None
        if payload.unique_code:
            query = select(Contact).where(Contact.unique_code == payload.unique_code)
        elif payload.qq_nickname:
            query = select(Contact).where(Contact.qq_nickname == payload.qq_nickname)

        contact = self.db.scalar(query) if query is not None else None
        if contact is not None:
            return contact

        contact = Contact(
            qq_nickname=payload.qq_nickname or payload.remark_name or "unknown",
            remark_name=payload.remark_name,
            unique_code=payload.unique_code,
            group_tag=payload.group_tag,
            enabled=True,
        )
        self.db.add(contact)
        self.db.flush()
        return contact

    def _get_task(self, task_id: str) -> SendTask:
        stmt = (
            select(SendTask)
            .options(selectinload(SendTask.recipients), selectinload(SendTask.audit_records))
            .where(SendTask.id == task_id)
        )
        task = self.db.scalar(stmt)
        if task is None:
            raise DomainError(f"Task {task_id} not found.", HTTPStatus.NOT_FOUND)
        return task

    def _to_task_read(self, task_id: str) -> TaskRead:
        task = self._get_task(task_id)
        return TaskRead.from_orm(task)

    def _task_snapshot(self, task: SendTask) -> dict:
        return {
            "task_status": str(task.task_status),
            "audit_status": str(task.audit_status),
            "planned_at": task.planned_at.isoformat(),
            "risk_flags": task.risk_flags,
        }
