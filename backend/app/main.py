from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI

from app.api import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.core.middleware import RequestContextMiddleware
from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.services.qq_adapter.base import get_qq_adapter
from app.services.scheduler.service import get_task_scheduler
from app.services.tasks import TaskService


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    setup_logging(settings.debug)
    init_db()

    scheduler = get_task_scheduler()
    scheduler.configure_executor(_execute_scheduled_task)
    scheduler.start()
    adapter_ready = get_qq_adapter().probe()
    if not adapter_ready:
        logger.warning(
            "QQ adapter probe failed or is not configured. This is expected until 执行者B wires desktop automation."
        )

    with SessionLocal() as db:
        TaskService(db).restore_schedules()

    logger.info("Application started at %s", datetime.utcnow().isoformat())
    yield
    scheduler.shutdown()
    logger.info("Application stopped")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        version="0.1.0",
        lifespan=lifespan,
    )
    app.add_middleware(RequestContextMiddleware)
    app.include_router(api_router, prefix=settings.api_prefix)
    register_exception_handlers(app)

    @app.get("/health", tags=["system"])
    async def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    return app


def _execute_scheduled_task(task_id: str) -> None:
    with SessionLocal() as db:
        TaskService(db).execute_task(task_id=task_id, operator="scheduler")


app = create_app()
