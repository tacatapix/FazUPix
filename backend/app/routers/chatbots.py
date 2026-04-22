from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Chatbot, User
from app.schemas.common import ChatbotIn, ChatbotOut
from app.services.chatbot_engine import default_flow

router = APIRouter(prefix="/chatbots", tags=["chatbots"])


@router.get("", response_model=list[ChatbotOut])
def list_bots(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[Chatbot]:
    return (
        db.query(Chatbot)
        .filter(Chatbot.workspace_id == user.workspace_id)
        .order_by(Chatbot.created_at.desc())
        .all()
    )


@router.post("", response_model=ChatbotOut)
def create_bot(
    payload: ChatbotIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Chatbot:
    data = payload.model_dump()
    if not data.get("flow") or not data["flow"].get("nodes"):
        data["flow"] = default_flow()
    bot = Chatbot(workspace_id=user.workspace_id, **data)
    db.add(bot)
    db.commit()
    db.refresh(bot)
    return bot


@router.get("/{bot_id}", response_model=ChatbotOut)
def get_bot(
    bot_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Chatbot:
    bot = _get(db, bot_id, user)
    return bot


@router.put("/{bot_id}", response_model=ChatbotOut)
def update_bot(
    bot_id: int,
    payload: ChatbotIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Chatbot:
    bot = _get(db, bot_id, user)
    for k, v in payload.model_dump().items():
        setattr(bot, k, v)
    db.commit()
    db.refresh(bot)
    return bot


@router.delete("/{bot_id}", status_code=204)
def delete_bot(
    bot_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    bot = _get(db, bot_id, user)
    db.delete(bot)
    db.commit()


@router.get("/templates/default")
def get_default_template() -> dict:
    return default_flow()


def _get(db: Session, bot_id: int, user: User) -> Chatbot:
    bot = (
        db.query(Chatbot)
        .filter(Chatbot.id == bot_id, Chatbot.workspace_id == user.workspace_id)
        .first()
    )
    if not bot:
        raise HTTPException(404, "Chatbot não encontrado")
    return bot
