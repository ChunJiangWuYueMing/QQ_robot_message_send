from __future__ import annotations

import uuid

from sqlalchemy import Boolean, Float, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import ParseInputType, ParseStatus


class ParseRequest(Base, TimestampMixin):
    __tablename__ = "parse_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    input_type: Mapped[ParseInputType] = mapped_column(String(32), nullable=False)
    source_payload: Mapped[str] = mapped_column(Text, nullable=False)
    ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    llm_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    structured_result: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    provider_trace: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[ParseStatus] = mapped_column(String(32), default=ParseStatus.PENDING, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    needs_attention: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by: Mapped[str] = mapped_column(String(64), nullable=False, default="system")

    tasks = relationship("SendTask", back_populates="parse_request")
