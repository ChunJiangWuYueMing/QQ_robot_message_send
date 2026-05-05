from __future__ import annotations

from datetime import datetime
from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.services.export.service import ExportService


router = APIRouter(prefix="/export")


@router.get("/send-logs")
def export_send_logs(
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    db: Session = Depends(get_db),
) -> StreamingResponse:
    data, filename = ExportService(db).export_send_logs(start_at=start_at, end_at=end_at)
    return _to_response(data, filename)


@router.get("/stats")
def export_stats(
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    db: Session = Depends(get_db),
) -> StreamingResponse:
    data, filename = ExportService(db).export_stats(start_at=start_at, end_at=end_at)
    return _to_response(data, filename)


@router.get("/audit-records")
def export_audit_records(
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    db: Session = Depends(get_db),
) -> StreamingResponse:
    data, filename = ExportService(db).export_audit_records(start_at=start_at, end_at=end_at)
    return _to_response(data, filename)


def _to_response(data: bytes, filename: str) -> StreamingResponse:
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(
        BytesIO(data),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )
