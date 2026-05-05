from __future__ import annotations

import secrets
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.core.config import get_settings


security = HTTPBasic(auto_error=False)


@dataclass(slots=True)
class AuthContext:
    username: str


def require_basic_auth(
    credentials: Annotated[HTTPBasicCredentials | None, Depends(security)] = None,
) -> AuthContext:
    settings = get_settings()
    if not settings.auth_enabled:
        return AuthContext(username=settings.default_created_by)

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Basic"},
        )

    username_ok = secrets.compare_digest(credentials.username, settings.access_username)
    password_ok = secrets.compare_digest(credentials.password, settings.access_password)
    if not (username_ok and password_ok):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return AuthContext(username=credentials.username)
