from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import DomainError
from app.models.contact import Contact
from app.schemas.contact import ContactCreate, ContactListResponse, ContactRead, ContactUpdate


class ContactService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_contacts(
        self,
        enabled: bool | None = None,
        group_tag: str | None = None,
        keyword: str | None = None,
    ) -> ContactListResponse:
        stmt = select(Contact).order_by(Contact.created_at.desc())
        if enabled is not None:
            stmt = stmt.where(Contact.enabled.is_(enabled))
        if group_tag:
            stmt = stmt.where(Contact.group_tag == group_tag)
        if keyword:
            like_value = f"%{keyword}%"
            stmt = stmt.where(
                or_(
                    Contact.qq_nickname.like(like_value),
                    Contact.remark_name.like(like_value),
                    Contact.unique_code.like(like_value),
                )
            )

        items = list(self.db.scalars(stmt))
        return ContactListResponse(items=[ContactRead.from_orm(item) for item in items], total=len(items))

    def create_contact(self, payload: ContactCreate) -> ContactRead:
        if payload.unique_code:
            self._ensure_unique_code(payload.unique_code)

        contact = Contact(
            qq_nickname=payload.qq_nickname,
            remark_name=payload.remark_name,
            unique_code=payload.unique_code,
            group_tag=payload.group_tag,
            enabled=payload.enabled,
        )
        self.db.add(contact)
        self.db.commit()
        self.db.refresh(contact)
        return ContactRead.from_orm(contact)

    def update_contact(self, contact_id: str, payload: ContactUpdate) -> ContactRead:
        contact = self._get_contact(contact_id)
        if payload.unique_code and payload.unique_code != contact.unique_code:
            self._ensure_unique_code(payload.unique_code)

        for field in ("qq_nickname", "remark_name", "unique_code", "group_tag", "enabled"):
            value = getattr(payload, field)
            if value is not None:
                setattr(contact, field, value)

        self.db.commit()
        self.db.refresh(contact)
        return ContactRead.from_orm(contact)

    def delete_contact(self, contact_id: str) -> ContactRead:
        contact = self._get_contact(contact_id)
        contact.enabled = False
        self.db.commit()
        self.db.refresh(contact)
        return ContactRead.from_orm(contact)

    def _get_contact(self, contact_id: str) -> Contact:
        contact = self.db.get(Contact, contact_id)
        if contact is None:
            raise DomainError(f"Contact {contact_id} not found.", 404)
        return contact

    def _ensure_unique_code(self, unique_code: str) -> None:
        existing = self.db.scalar(select(Contact).where(Contact.unique_code == unique_code))
        if existing is not None:
            raise DomainError(f"unique_code {unique_code} already exists.")
