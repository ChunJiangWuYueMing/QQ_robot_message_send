from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.log import SendLogListResponse
from app.services.tasks import TaskService


router = APIRouter(prefix="/logs")


@router.get("", response_model=SendLogListResponse)
def list_logs(
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: str | None = None,
    contact_id: str | None = None,
    start_at: datetime | None = None,
    end_at: datetime | None = None,
) -> SendLogListResponse:
    return TaskService(db).list_logs(
        page=page,
        page_size=page_size,
        status=status,
        contact_id=contact_id,
        start_at=start_at,
        end_at=end_at,
    )
