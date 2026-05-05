from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.stats import StatsOverviewResponse
from app.services.stats.service import StatsService


router = APIRouter(prefix="/stats")


@router.get("/overview", response_model=StatsOverviewResponse)
def get_overview(
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    db: Session = Depends(get_db),
) -> StatsOverviewResponse:
    return StatsService(db).get_overview(start_at=start_at, end_at=end_at)
