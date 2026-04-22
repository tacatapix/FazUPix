import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import get_db
from app.models import (
    Chatbot,
    ChatbotRun,
    Contact,
    Conversation,
    ConversationStatus,
    Message,
    MessageDirection,
    MessageStatus,
    Workspace,
)
from app.services.chatbot_engine import run_step
from app.services.realtime import ws_manager
from app.services.whatsapp import whatsapp_client

log = logging.getLogger(__name__)
router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.get("/whatsapp")
def verify_webhook(request: Request) -> PlainTextResponse:
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge", "")
    if mode == "subscribe" and token == settings.whatsapp_verify_token:
        return PlainTextResponse(challenge)
    raise HTTPException(403, "verify_token inválido")


@router.post("/whatsapp")
async def receive_webhook(request: Request, db: Session = Depends(get_db)) -> dict:
    payload = await request.json()
    log.info("Webhook WhatsApp: %s", payload)
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            messages = value.get("messages", [])
            contacts = value.get("contacts", [])
            phone_id = value.get("metadata", {}).get("phone_number_id")
            workspace = _pick_workspace(db, phone_id)
            if not workspace:
                continue
            for i, msg in enumerate(messages):
                from_phone = msg.get("from")
                body = _extract_text(msg)
                wa_id = msg.get("id")
                profile_name = (
                    contacts[i].get("profile", {}).get("name") if i < len(contacts) else None
                )
                await _handle_inbound(db, workspace, from_phone, body, wa_id, profile_name)
    return {"status": "ok"}


def _extract_text(msg: dict) -> str:
    t = msg.get("type")
    if t == "text":
        return msg.get("text", {}).get("body", "")
    if t == "button":
        return msg.get("button", {}).get("text", "")
    if t == "interactive":
        inter = msg.get("interactive", {})
        if "button_reply" in inter:
            return inter["button_reply"].get("title", "")
        if "list_reply" in inter:
            return inter["list_reply"].get("title", "")
    return f"[{t}]"


def _pick_workspace(db: Session, phone_id: str | None) -> Workspace | None:
    if phone_id:
        w = db.query(Workspace).filter(Workspace.whatsapp_phone_id == phone_id).first()
        if w:
            return w
    return db.query(Workspace).order_by(Workspace.id).first()


async def _handle_inbound(
    db: Session,
    workspace: Workspace,
    from_phone: str,
    body: str,
    wa_id: str | None,
    profile_name: str | None,
) -> None:
    contact = (
        db.query(Contact)
        .filter(Contact.workspace_id == workspace.id, Contact.phone == from_phone)
        .first()
    )
    if not contact:
        contact = Contact(workspace_id=workspace.id, phone=from_phone, name=profile_name)
        db.add(contact)
        db.flush()

    conv = (
        db.query(Conversation)
        .filter(
            Conversation.contact_id == contact.id,
            Conversation.status.in_(
                [ConversationStatus.open, ConversationStatus.pending, ConversationStatus.bot]
            ),
        )
        .first()
    )
    if not conv:
        conv = Conversation(
            workspace_id=workspace.id,
            contact_id=contact.id,
            status=ConversationStatus.bot,
        )
        db.add(conv)
        db.flush()

    msg = Message(
        conversation_id=conv.id,
        direction=MessageDirection.inbound,
        body=body,
        status=MessageStatus.delivered,
        wa_message_id=wa_id,
        sender="contact",
    )
    db.add(msg)
    conv.last_message_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(msg)

    await ws_manager.broadcast(
        workspace.id,
        "message.new",
        {"id": msg.id, "conversation_id": conv.id, "body": body, "direction": "inbound"},
    )

    if conv.status == ConversationStatus.bot:
        await _run_bot(db, workspace, conv, body)


async def _run_bot(db: Session, workspace: Workspace, conv: Conversation, user_input: str) -> None:
    run = (
        db.query(ChatbotRun)
        .filter(ChatbotRun.conversation_id == conv.id, ChatbotRun.finished == False)  # noqa: E712
        .first()
    )
    if not run:
        bot = (
            db.query(Chatbot)
            .filter(
                Chatbot.workspace_id == workspace.id,
                Chatbot.is_active == True,  # noqa: E712
                Chatbot.is_default == True,  # noqa: E712
            )
            .first()
        )
        if not bot:
            bot = (
                db.query(Chatbot)
                .filter(Chatbot.workspace_id == workspace.id, Chatbot.is_active == True)  # noqa: E712
                .first()
            )
        if not bot:
            return
        run = ChatbotRun(chatbot_id=bot.id, conversation_id=conv.id, current_node="start")
        db.add(run)
        db.flush()
        first_input = None
    else:
        first_input = user_input

    bot = run.chatbot
    step, new_node, new_ctx = run_step(bot.flow, run.current_node, run.context, first_input)
    run.current_node = new_node
    run.context = new_ctx

    if step.text_to_send:
        await whatsapp_client.send_text(conv.contact.phone, step.text_to_send)
        out = Message(
            conversation_id=conv.id,
            direction=MessageDirection.outbound,
            body=step.text_to_send,
            status=MessageStatus.sent,
            sender="bot",
        )
        db.add(out)
        conv.last_message_at = datetime.now(timezone.utc)

    if step.finished:
        run.finished = True
        conv.status = ConversationStatus.open  # passa para atendente humano

    db.commit()
