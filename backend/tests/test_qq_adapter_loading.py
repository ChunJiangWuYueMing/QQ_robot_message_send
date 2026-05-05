from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models import *  # noqa: F401,F403
from app.models.system_config import SystemConfig
from app.services.qq_adapter.base import StubQQAdapter, get_qq_adapter


def test_get_qq_adapter_returns_stub_when_backend_missing():
    adapter = get_qq_adapter()
    assert isinstance(adapter, StubQQAdapter)


def test_get_qq_adapter_handles_unavailable_desktop_backend():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, future=True)()
    session.add(SystemConfig(config_key="automation_mode", config_value="desktop_automation", value_type="plain"))
    session.add(SystemConfig(config_key="qq_adapter_import_path", config_value="missing.module:create", value_type="plain"))
    session.commit()

    adapter = get_qq_adapter(session)
    result = adapter.send_message(payload=type("Payload", (), {"recipient_name": "A"})())
    assert result.success is False
    assert "desktop_automation adapter unavailable" in result.detail
