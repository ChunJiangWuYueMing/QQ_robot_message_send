from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.contact import ContactCreate, ContactListResponse, ContactRead, ContactUpdate
from app.services.contacts import ContactService


router = APIRouter(prefix="/contacts")


@router.get("", response_model=ContactListResponse)
def list_contacts(
    db: Session = Depends(get_db),
    enabled: bool | None = None,
    group_tag: str | None = None,
    keyword: str | None = Query(default=None, alias="q"),
) -> ContactListResponse:
    return ContactService(db).list_contacts(enabled=enabled, group_tag=group_tag, keyword=keyword)


@router.post("", response_model=ContactRead, status_code=status.HTTP_201_CREATED)
def create_contact(payload: ContactCreate, db: Session = Depends(get_db)) -> ContactRead:
    return ContactService(db).create_contact(payload)


@router.put("/{contact_id}", response_model=ContactRead)
def update_contact(contact_id: str, payload: ContactUpdate, db: Session = Depends(get_db)) -> ContactRead:
    return ContactService(db).update_contact(contact_id, payload)


@router.delete("/{contact_id}", response_model=ContactRead)
def delete_contact(contact_id: str, db: Session = Depends(get_db)) -> ContactRead:
    return ContactService(db).delete_contact(contact_id)
