from __future__ import annotations

from pydantic import BaseModel


class ORMBaseModel(BaseModel):
    class Config:
        orm_mode = True
