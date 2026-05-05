from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models import *  # noqa: F401,F403
from app.schemas.contact import ContactCreate, ContactUpdate
from app.schemas.system_settings import QuietHoursConfig, SystemSettingsUpdate
from app.services.contacts import ContactService
from app.services.system_settings import SystemSettingsService


def build_session():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, future=True)()


def test_contact_crud_flow():
    session = build_session()
    service = ContactService(session)

    created = service.create_contact(ContactCreate(qq_nickname="Alice", unique_code="alice-1"))
    updated = service.update_contact(created.id, ContactUpdate(group_tag="team-a"))
    deleted = service.delete_contact(created.id)

    assert updated.group_tag == "team-a"
    assert deleted.enabled is False


def test_settings_round_trip():
    session = build_session()
    service = SystemSettingsService(session)

    updated = service.update_settings(
        SystemSettingsUpdate(
            automation_mode="desktop_automation",
            qq_adapter_import_path="automation.qq_client_probe.adapter:create_adapter",
            quiet_hours=QuietHoursConfig(start=22, end=8),
            command_whitelist=["status", "help"],
        )
    )

    assert updated.automation_mode == "desktop_automation"
    assert updated.quiet_hours.start == 22
    assert updated.command_whitelist == ["status", "help"]
