from fastapi import APIRouter, Depends

from app.api.routes import contacts, export, logs, parse, settings, stats, tasks
from app.core.security import require_basic_auth


api_router = APIRouter(dependencies=[Depends(require_basic_auth)])
api_router.include_router(tasks.router, tags=["tasks"])
api_router.include_router(logs.router, tags=["logs"])
api_router.include_router(stats.router, tags=["stats"])
api_router.include_router(parse.router, tags=["parse"])
api_router.include_router(contacts.router, tags=["contacts"])
api_router.include_router(settings.router, tags=["settings"])
api_router.include_router(export.router, tags=["export"])
