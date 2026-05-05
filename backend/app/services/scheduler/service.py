from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime
from functools import lru_cache

from app.core.config import get_settings

try:
    from apscheduler.schedulers.background import BackgroundScheduler
except ImportError:  # pragma: no cover
    BackgroundScheduler = None


logger = logging.getLogger(__name__)


class TaskScheduler:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._executor: Callable[[str], None] | None = None
        self._scheduler = None
        if BackgroundScheduler is not None and self.settings.scheduler_enabled:
            self._scheduler = BackgroundScheduler(timezone=self.settings.scheduler_timezone)

    def configure_executor(self, executor: Callable[[str], None]) -> None:
        self._executor = executor

    def start(self) -> None:
        if self._scheduler is not None and not self._scheduler.running:
            self._scheduler.start()
            logger.info("Task scheduler started")

    def shutdown(self) -> None:
        if self._scheduler is not None and self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("Task scheduler stopped")

    def schedule_task(self, task_id: str, planned_at: datetime) -> None:
        if self._scheduler is None:
            logger.warning("APScheduler not available; task %s was not registered", task_id)
            return
        if self._executor is None:
            logger.warning("Scheduler executor not configured; task %s was not registered", task_id)
            return
        self._scheduler.add_job(
            self._executor,
            "date",
            run_date=planned_at,
            args=[task_id],
            id=task_id,
            replace_existing=True,
        )

    def remove_task(self, task_id: str) -> None:
        if self._scheduler is None:
            return
        job = self._scheduler.get_job(task_id)
        if job is not None:
            job.remove()


@lru_cache
def get_task_scheduler() -> TaskScheduler:
    return TaskScheduler()
