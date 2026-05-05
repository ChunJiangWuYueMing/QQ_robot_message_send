from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models import *  # noqa: F401,F403
from app.models.enums import AuditStatus, TaskStatus
from app.schemas.task import ApproveTaskRequest, RetryTaskRequest, TaskCreate, TaskRecipientInput, TaskUpdate
from app.services.tasks import TaskService


def build_session():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, future=True)()


def test_update_task_resets_audit_when_core_fields_change():
    session = build_session()
    service = TaskService(session)
    created = service.create_task(
        TaskCreate(
            title="t1",
            message_content="hello",
            planned_at=datetime.now() + timedelta(hours=1),
            recipients=[TaskRecipientInput(qq_nickname="Alice")],
            audit_required=True,
        )
    )
    approved = service.approve_task(created.id, ApproveTaskRequest())
    updated = service.update_task(created.id, TaskUpdate(message_content="new", updated_by="tester"))

    assert str(approved.audit_status) == "approved"
    assert str(updated.audit_status) == "pending"
    assert str(updated.task_status) == "pending_audit"


def test_cancel_and_retry_task():
    session = build_session()
    service = TaskService(session)
    created = service.create_task(
        TaskCreate(
            title="t2",
            message_content="hello",
            planned_at=datetime.now() + timedelta(hours=1),
            recipients=[TaskRecipientInput(qq_nickname="Alice")],
            audit_required=False,
        )
    )
    cancelled = service.cancel_task(created.id, operator="tester")
    assert str(cancelled.task_status) == "cancelled"

    failed = service.create_task(
        TaskCreate(
            title="t3",
            message_content="hello",
            planned_at=datetime.now() + timedelta(hours=1),
            recipients=[TaskRecipientInput(qq_nickname="Bob")],
            audit_required=False,
        )
    )
    task_row = session.get(SendTask, failed.id)
    task_row.task_status = TaskStatus.FAILED
    task_row.audit_status = AuditStatus.WAIVED
    task_row.retry_count = 0
    session.commit()

    retried = service.retry_task(failed.id, RetryTaskRequest(operator="tester", execute_now=False))
    assert str(retried.task_status) == "scheduled"
