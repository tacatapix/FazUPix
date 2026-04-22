from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.database import SessionLocal, get_db
from app.deps import get_current_user
from app.models import Call, Campaign, Chatbot, Contact, Conversation, ConversationStatus, Message, User
from app.schemas.common import DashboardStats
from app.services.realtime import ws_manager

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> DashboardStats:
    today = datetime.now(timezone.utc) - timedelta(hours=24)
    ws_id = user.workspace_id
    return DashboardStats(
        contacts=db.query(func.count(Contact.id)).filter(Contact.workspace_id == ws_id).scalar() or 0,
        conversations_open=db.query(func.count(Conversation.id))
        .filter(
            Conversation.workspace_id == ws_id,
            Conversation.status.in_([ConversationStatus.open, ConversationStatus.pending]),
        )
        .scalar()
        or 0,
        conversations_resolved=db.query(func.count(Conversation.id))
        .filter(Conversation.workspace_id == ws_id, Conversation.status == ConversationStatus.resolved)
        .scalar()
        or 0,
        messages_today=db.query(func.count(Message.id))
        .join(Conversation, Conversation.id == Message.conversation_id)
        .filter(Conversation.workspace_id == ws_id, Message.created_at >= today)
        .scalar()
        or 0,
        chatbots_active=db.query(func.count(Chatbot.id))
        .filter(Chatbot.workspace_id == ws_id, Chatbot.is_active == True)  # noqa: E712
        .scalar()
        or 0,
        campaigns=db.query(func.count(Campaign.id)).filter(Campaign.workspace_id == ws_id).scalar() or 0,
        calls_today=db.query(func.count(Call.id))
        .filter(Call.workspace_id == ws_id, Call.started_at >= today)
        .scalar()
        or 0,
    )


ws_router = APIRouter()


@ws_router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket, token: str = "") -> None:
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=4401)
        return
    user_id = payload.get("sub")
    db = SessionLocal()
    try:
        user = db.get(User, int(user_id)) if user_id else None
        if not user:
            await websocket.close(code=4401)
            return
        workspace_id = user.workspace_id
    finally:
        db.close()

    await ws_manager.connect(workspace_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await ws_manager.disconnect(workspace_id, websocket)
