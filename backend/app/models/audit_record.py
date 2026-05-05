from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import AuditAction


class AuditRecord(Base, TimestampMixin):
    __tablename__ = "audit_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id: Mapped[str] = mapped_column(ForeignKey("send_tasks.id"), nullable=False)
    action: Mapped[AuditAction] = mapped_column(String(32), nullable=False)
    auditor: Mapped[str] = mapped_column(String(64), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    before_snapshot: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    after_snapshot: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    task = relationship("SendTask", back_populates="audit_records")
