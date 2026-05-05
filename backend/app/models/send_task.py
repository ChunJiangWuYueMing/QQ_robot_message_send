from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import AuditStatus, ExecutionPolicy, RecipientStatus, TaskSource, TaskStatus


class SendTask(Base, TimestampMixin):
    __tablename__ = "send_tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    message_content: Mapped[str] = mapped_column(Text, nullable=False)
    attachment_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    planned_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    task_status: Mapped[TaskStatus] = mapped_column(String(32), default=TaskStatus.DRAFT, nullable=False)
    audit_status: Mapped[AuditStatus] = mapped_column(
        String(32),
        default=AuditStatus.NOT_SUBMITTED,
        nullable=False,
    )
    source: Mapped[TaskSource] = mapped_column(String(32), default=TaskSource.MANUAL, nullable=False)
    execution_policy: Mapped[ExecutionPolicy] = mapped_column(
        String(32),
        default=ExecutionPolicy.ONCE,
        nullable=False,
    )
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_retry_count: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    created_by: Mapped[str] = mapped_column(String(64), nullable=False, default="system")
    audit_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    risk_flags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    executed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)

    template_id: Mapped[str | None] = mapped_column(ForeignKey("message_templates.id"), nullable=True)
    parse_request_id: Mapped[str | None] = mapped_column(ForeignKey("parse_requests.id"), nullable=True)

    template = relationship("MessageTemplate", back_populates="tasks")
    parse_request = relationship("ParseRequest", back_populates="tasks")
    recipients = relationship("SendTaskRecipient", back_populates="task", cascade="all, delete-orphan")
    send_logs = relationship("SendLog", back_populates="task", cascade="all, delete-orphan")
    audit_records = relationship("AuditRecord", back_populates="task", cascade="all, delete-orphan")


class SendTaskRecipient(Base, TimestampMixin):
    __tablename__ = "send_task_recipients"
    __table_args__ = (UniqueConstraint("task_id", "contact_id", name="uq_task_contact"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id: Mapped[str] = mapped_column(ForeignKey("send_tasks.id"), nullable=False)
    contact_id: Mapped[str] = mapped_column(ForeignKey("contacts.id"), nullable=False)
    recipient_name_snapshot: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[RecipientStatus] = mapped_column(
        String(32),
        default=RecipientStatus.PENDING,
        nullable=False,
    )
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)

    task = relationship("SendTask", back_populates="recipients")
    contact = relationship("Contact", back_populates="recipients")
    logs = relationship("SendLog", back_populates="recipient")
