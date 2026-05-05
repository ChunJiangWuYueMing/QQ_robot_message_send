from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models import *  # noqa: F401,F403
from app.schemas.task import TaskCreate, TaskRecipientInput
from app.services.tasks import TaskService


def test_create_task_defaults_to_draft_when_audit_required():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, future=True)()
    service = TaskService(session)

    task = service.create_task(
        TaskCreate(
            title="test",
            message_content="hello",
            planned_at=datetime.now() + timedelta(hours=1),
            recipients=[TaskRecipientInput(qq_nickname="Alice")],
            audit_required=True,
        )
    )
    assert str(task.task_status) == "draft"
