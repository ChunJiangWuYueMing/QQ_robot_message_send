from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models import *  # noqa: F401,F403
from app.models.system_config import SystemConfig
from app.schemas.parse import ParseTextRequest
from app.services.parser.service import ParserService


class DummyDB:
    def add(self, _obj):
        return None

    def commit(self):
        return None

    def refresh(self, obj):
        if getattr(obj, "id", None) is None:
            obj.id = "parse-1"


def build_session():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, future=True)()


def test_parse_text_extracts_basic_fields():
    service = ParserService(DummyDB())
    response = service.parse_text(
        ParseTextRequest(
            text="收件人: 张三\n请在 2026-05-03 18:30 发送：今晚开会提醒",
            created_by="tester",
        )
    )
    assert response.draft.recipients[0].qq_nickname == "张三"
    assert response.draft.planned_at == datetime(2026, 5, 3, 18, 30)
    assert response.provider_trace.llm.status == "stub_fallback"


def test_parse_text_uses_configured_provider_path():
    session = build_session()
    session.add(
        SystemConfig(
            config_key="llm_backend_path",
            config_value="tests.provider_stubs:create_successful_llm_provider",
            value_type="plain",
        )
    )
    session.commit()

    response = ParserService(session).parse_text(ParseTextRequest(text="hello", created_by="tester"))
    assert response.provider_trace.llm.status == "success"
    assert response.provider_trace.llm.provider == "test_llm"
    assert response.draft.recipients[0].qq_nickname == "测试对象"


def test_parse_text_degrades_when_provider_fails():
    session = build_session()
    session.add(
        SystemConfig(
            config_key="llm_backend_path",
            config_value="tests.provider_stubs:create_failing_llm_provider",
            value_type="plain",
        )
    )
    session.commit()

    response = ParserService(session).parse_text(
        ParseTextRequest(text="收件人: 张三\n请在 2026-05-03 18:30 发送提醒", created_by="tester")
    )
    assert response.provider_trace.llm.status == "degraded_fallback"
    assert response.provider_trace.used_fallback is True
    assert "Configured LLM provider failed" in " ".join(response.draft.warnings)


class DummyUploadFile:
    def __init__(self, filename: str, payload: bytes) -> None:
        self.filename = filename
        self._payload = payload

    async def read(self) -> bytes:
        return self._payload


def test_parse_image_uses_configured_ocr_provider_path():
    session = build_session()
    session.add(
        SystemConfig(
            config_key="ocr_backend_path",
            config_value="tests.provider_stubs:create_successful_ocr_provider",
            value_type="plain",
        )
    )
    session.add(
        SystemConfig(
            config_key="llm_backend_path",
            config_value="tests.provider_stubs:create_successful_llm_provider",
            value_type="plain",
        )
    )
    session.commit()

    import asyncio

    response = asyncio.run(
        ParserService(session).parse_image(DummyUploadFile("x.txt", "hello from image".encode("utf-8")))
    )
    assert response.provider_trace.ocr.status == "success"
    assert response.provider_trace.llm.status == "success"
