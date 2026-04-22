from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Contact, User
from app.schemas.common import ContactIn, ContactOut

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.get("", response_model=list[ContactOut])
def list_contacts(
    q: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Contact]:
    query = db.query(Contact).filter(Contact.workspace_id == user.workspace_id)
    if q:
        like = f"%{q}%"
        query = query.filter((Contact.name.ilike(like)) | (Contact.phone.ilike(like)))
    return query.order_by(Contact.created_at.desc()).limit(500).all()


@router.post("", response_model=ContactOut)
def create_contact(
    payload: ContactIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Contact:
    exists = (
        db.query(Contact)
        .filter(Contact.workspace_id == user.workspace_id, Contact.phone == payload.phone)
        .first()
    )
    if exists:
        raise HTTPException(400, "Contato com esse telefone já existe")
    contact = Contact(workspace_id=user.workspace_id, **payload.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@router.get("/{contact_id}", response_model=ContactOut)
def get_contact(
    contact_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Contact:
    contact = (
        db.query(Contact)
        .filter(Contact.id == contact_id, Contact.workspace_id == user.workspace_id)
        .first()
    )
    if not contact:
        raise HTTPException(404, "Contato não encontrado")
    return contact


@router.put("/{contact_id}", response_model=ContactOut)
def update_contact(
    contact_id: int,
    payload: ContactIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Contact:
    contact = (
        db.query(Contact)
        .filter(Contact.id == contact_id, Contact.workspace_id == user.workspace_id)
        .first()
    )
    if not contact:
        raise HTTPException(404, "Contato não encontrado")
    for k, v in payload.model_dump().items():
        setattr(contact, k, v)
    db.commit()
    db.refresh(contact)
    return contact


@router.delete("/{contact_id}", status_code=204)
def delete_contact(
    contact_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    contact = (
        db.query(Contact)
        .filter(Contact.id == contact_id, Contact.workspace_id == user.workspace_id)
        .first()
    )
    if not contact:
        raise HTTPException(404, "Contato não encontrado")
    db.delete(contact)
    db.commit()
