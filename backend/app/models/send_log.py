from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import LogStatus


class SendLog(Base):
    __tablename__ = "send_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id: Mapped[str] = mapped_column(ForeignKey("send_tasks.id"), nullable=False)
    recipient_id: Mapped[str] = mapped_column(ForeignKey("send_task_recipients.id"), nullable=False)
    contact_id: Mapped[str] = mapped_column(ForeignKey("contacts.id"), nullable=False)
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[LogStatus] = mapped_column(String(32), nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    verification_payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    attempt_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    task = relationship("SendTask", back_populates="send_logs")
    recipient = relationship("SendTaskRecipient", back_populates="logs")
