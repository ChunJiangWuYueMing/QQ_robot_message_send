from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMBaseModel


class ContactCreate(BaseModel):
    qq_nickname: str = Field(min_length=1, max_length=128)
    remark_name: str | None = Field(default=None, max_length=128)
    unique_code: str | None = Field(default=None, max_length=128)
    group_tag: str | None = Field(default=None, max_length=128)
    enabled: bool = True


class ContactUpdate(BaseModel):
    qq_nickname: str | None = Field(default=None, min_length=1, max_length=128)
    remark_name: str | None = Field(default=None, max_length=128)
    unique_code: str | None = Field(default=None, max_length=128)
    group_tag: str | None = Field(default=None, max_length=128)
    enabled: bool | None = None


class ContactRead(ORMBaseModel):
    id: str
    qq_nickname: str
    remark_name: str | None
    unique_code: str | None
    group_tag: str | None
    enabled: bool
    created_at: datetime
    updated_at: datetime


class ContactListResponse(BaseModel):
    items: list[ContactRead]
    total: int
