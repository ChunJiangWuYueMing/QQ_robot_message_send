from __future__ import annotations

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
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
from app.services.tasks import TaskService


router = APIRouter(prefix="/tasks")


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)) -> TaskRead:
    return TaskService(db).create_task(payload)


@router.get("", response_model=TaskListResponse)
def list_tasks(
    db: Session = Depends(get_db),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    task_status: str | None = None,
    audit_status: str | None = None,
    start_at: datetime | None = None,
    end_at: datetime | None = None,
) -> TaskListResponse:
    return TaskService(db).list_tasks(
        page=page,
        page_size=page_size,
        task_status=task_status,
        audit_status=audit_status,
        start_at=start_at,
        end_at=end_at,
    )


@router.put("/{task_id}", response_model=TaskRead)
def update_task(task_id: str, payload: TaskUpdate, db: Session = Depends(get_db)) -> TaskRead:
    return TaskService(db).update_task(task_id, payload)


@router.post("/{task_id}/submit-audit", response_model=TaskRead)
def submit_audit(
    task_id: str,
    payload: SubmitAuditRequest,
    db: Session = Depends(get_db),
) -> TaskRead:
    return TaskService(db).submit_audit(task_id, payload)


@router.post("/{task_id}/approve", response_model=TaskRead)
def approve_task(
    task_id: str,
    payload: ApproveTaskRequest,
    db: Session = Depends(get_db),
) -> TaskRead:
    return TaskService(db).approve_task(task_id, payload)


@router.post("/{task_id}/reject", response_model=TaskRead)
def reject_task(
    task_id: str,
    payload: RejectTaskRequest,
    db: Session = Depends(get_db),
) -> TaskRead:
    return TaskService(db).reject_task(task_id, payload)


@router.post("/{task_id}/execute-now", response_model=TaskRead)
def execute_task_now(task_id: str, db: Session = Depends(get_db)) -> TaskRead:
    return TaskService(db).execute_task(task_id=task_id, operator="manual")


@router.post("/{task_id}/cancel", response_model=TaskRead)
def cancel_task(task_id: str, db: Session = Depends(get_db)) -> TaskRead:
    return TaskService(db).cancel_task(task_id=task_id, operator="manual")


@router.post("/{task_id}/retry", response_model=TaskRead)
def retry_task(task_id: str, payload: RetryTaskRequest, db: Session = Depends(get_db)) -> TaskRead:
    return TaskService(db).retry_task(task_id=task_id, payload=payload)
