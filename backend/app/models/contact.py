from __future__ import annotations

import uuid

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Contact(Base, TimestampMixin):
    __tablename__ = "contacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    qq_nickname: Mapped[str] = mapped_column(String(128), nullable=False)
    remark_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    unique_code: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)
    group_tag: Mapped[str | None] = mapped_column(String(128), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    recipients = relationship("SendTaskRecipient", back_populates="contact")
