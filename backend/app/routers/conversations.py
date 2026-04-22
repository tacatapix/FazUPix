from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.deps import get_current_user
from app.models import Contact, Conversation, ConversationStatus, Message, MessageDirection, MessageStatus, User
from app.schemas.common import ConversationOut, ConversationWithContactOut, MessageIn, MessageOut
from app.services.realtime import ws_manager
from app.services.whatsapp import whatsapp_client

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("", response_model=list[ConversationWithContactOut])
def list_conversations(
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[dict]:
    query = (
        db.query(Conversation)
        .options(selectinload(Conversation.contact))
        .filter(Conversation.workspace_id == user.workspace_id)
    )
    if status:
        query = query.filter(Conversation.status == status)
    convs = query.order_by(Conversation.last_message_at.desc()).limit(200).all()
    return [
        ConversationWithContactOut.model_validate({
            **ConversationOut.model_validate(c).model_dump(),
            "contact": c.contact,
            "unread_count": 0,
        })
        for c in convs
    ]


@router.post("/{contact_id}", response_model=ConversationOut)
def open_conversation(
    contact_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Conversation:
    contact = (
        db.query(Contact)
        .filter(Contact.id == contact_id, Contact.workspace_id == user.workspace_id)
        .first()
    )
    if not contact:
        raise HTTPException(404, "Contato não encontrado")
    existing = (
        db.query(Conversation)
        .filter(
            Conversation.contact_id == contact_id,
            Conversation.status.in_([ConversationStatus.open, ConversationStatus.pending]),
        )
        .first()
    )
    if existing:
        return existing
    conv = Conversation(
        workspace_id=user.workspace_id, contact_id=contact_id, status=ConversationStatus.open
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


@router.get("/{conversation_id}/messages", response_model=list[MessageOut])
def list_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Message]:
    conv = _get_conv(db, conversation_id, user)
    return list(conv.messages)


@router.post("/{conversation_id}/messages", response_model=MessageOut)
async def send_message(
    conversation_id: int,
    payload: MessageIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Message:
    conv = _get_conv(db, conversation_id, user)
    msg = Message(
        conversation_id=conv.id,
        direction=MessageDirection.outbound,
        body=payload.body,
        media_url=payload.media_url,
        status=MessageStatus.pending,
        sender="agent",
    )
    db.add(msg)

    try:
        resp = await whatsapp_client.send_text(conv.contact.phone, payload.body)
        msg.wa_message_id = (resp.get("messages") or [{}])[0].get("id")
        msg.status = MessageStatus.sent
    except Exception:  # pragma: no cover
        msg.status = MessageStatus.failed

    conv.last_message_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(msg)

    await ws_manager.broadcast(
        user.workspace_id,
        "message.new",
        MessageOut.model_validate(msg).model_dump(),
    )
    return msg


@router.post("/{conversation_id}/assign/{agent_id}", response_model=ConversationOut)
def assign(
    conversation_id: int,
    agent_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Conversation:
    conv = _get_conv(db, conversation_id, user)
    agent = db.query(User).filter(User.id == agent_id, User.workspace_id == user.workspace_id).first()
    if not agent:
        raise HTTPException(404, "Agente não encontrado")
    conv.assigned_agent_id = agent.id
    db.commit()
    db.refresh(conv)
    return conv


@router.post("/{conversation_id}/status/{status}", response_model=ConversationOut)
def change_status(
    conversation_id: int,
    status: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Conversation:
    conv = _get_conv(db, conversation_id, user)
    try:
        conv.status = ConversationStatus(status)
    except ValueError:
        raise HTTPException(400, "Status inválido")
    db.commit()
    db.refresh(conv)
    return conv


def _get_conv(db: Session, conversation_id: int, user: User) -> Conversation:
    conv = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id, Conversation.workspace_id == user.workspace_id
        )
        .first()
    )
    if not conv:
        raise HTTPException(404, "Conversa não encontrada")
    return conv
