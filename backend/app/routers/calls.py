from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Call, CallStatus, Contact, User
from app.schemas.common import CallIn, CallOut
from app.services.whatsapp import whatsapp_client

router = APIRouter(prefix="/calls", tags=["calls"])


@router.get("", response_model=list[CallOut])
def list_calls(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[Call]:
    return (
        db.query(Call)
        .filter(Call.workspace_id == user.workspace_id)
        .order_by(Call.started_at.desc())
        .limit(100)
        .all()
    )


@router.post("", response_model=CallOut)
async def initiate(
    payload: CallIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Call:
    contact = (
        db.query(Contact)
        .filter(Contact.id == payload.contact_id, Contact.workspace_id == user.workspace_id)
        .first()
    )
    if not contact:
        raise HTTPException(404, "Contato não encontrado")
    call = Call(
        workspace_id=user.workspace_id,
        contact_id=contact.id,
        agent_id=user.id,
        direction="outbound",
        status=CallStatus.initiated,
    )
    db.add(call)
    db.commit()
    db.refresh(call)

    resp = await whatsapp_client.initiate_call(contact.phone)
    call.wa_call_id = resp.get("call_id") or (resp.get("calls") or [{}])[0].get("id") if isinstance(
        resp, dict
    ) else None
    if resp.get("error"):
        call.status = CallStatus.failed
    else:
        call.status = CallStatus.ringing
    db.commit()
    db.refresh(call)
    return call


@router.post("/{call_id}/end", response_model=CallOut)
def end_call(
    call_id: int,
    duration_seconds: int = 0,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Call:
    call = (
        db.query(Call)
        .filter(Call.id == call_id, Call.workspace_id == user.workspace_id)
        .first()
    )
    if not call:
        raise HTTPException(404, "Ligação não encontrada")
    call.status = CallStatus.completed
    call.duration_seconds = duration_seconds
    call.ended_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(call)
    return call
