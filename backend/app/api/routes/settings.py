from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.system_settings import SystemSettingsRead, SystemSettingsUpdate
from app.services.system_settings import SystemSettingsService


router = APIRouter(prefix="/settings")


@router.get("", response_model=SystemSettingsRead)
def get_settings(db: Session = Depends(get_db)) -> SystemSettingsRead:
    return SystemSettingsService(db).get_settings()


@router.put("", response_model=SystemSettingsRead)
def update_settings(payload: SystemSettingsUpdate, db: Session = Depends(get_db)) -> SystemSettingsRead:
    return SystemSettingsService(db).update_settings(payload)
