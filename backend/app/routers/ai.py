from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Conversation, KnowledgeDocument, Message, User
from app.schemas.common import (
    AIReplyOut,
    AIRequestIn,
    CopilotSuggestionIn,
    CopilotSuggestionOut,
    KnowledgeIn,
    KnowledgeOut,
)
from app.services.openai_agent import generate_reply, suggest_reply, summarize_conversation

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/reply", response_model=AIReplyOut)
def ai_reply(
    payload: AIRequestIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AIReplyOut:
    knowledge = []
    if payload.use_knowledge:
        docs = (
            db.query(KnowledgeDocument)
            .filter(KnowledgeDocument.workspace_id == user.workspace_id)
            .limit(10)
            .all()
        )
        knowledge = [f"{d.title}\n{d.content}" for d in docs]
    reply = generate_reply(
        payload.message, system_prompt=payload.system_prompt, knowledge=knowledge or None
    )
    return AIReplyOut(reply=reply)


@router.post("/copilot", response_model=CopilotSuggestionOut)
def copilot(
    payload: CopilotSuggestionIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CopilotSuggestionOut:
    conv = (
        db.query(Conversation)
        .filter(
            Conversation.id == payload.conversation_id,
            Conversation.workspace_id == user.workspace_id,
        )
        .first()
    )
    if not conv:
        return CopilotSuggestionOut(text="Conversa não encontrada.")
    history = [
        {
            "role": "user" if m.direction.value == "inbound" else "assistant",
            "content": m.body,
        }
        for m in conv.messages[-20:]
    ]
    if payload.mode == "summarize":
        text = summarize_conversation(history)
    else:
        text = suggest_reply(history)
    return CopilotSuggestionOut(text=text)


knowledge_router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@knowledge_router.get("", response_model=list[KnowledgeOut])
def list_knowledge(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[KnowledgeDocument]:
    return (
        db.query(KnowledgeDocument)
        .filter(KnowledgeDocument.workspace_id == user.workspace_id)
        .order_by(KnowledgeDocument.created_at.desc())
        .all()
    )


@knowledge_router.post("", response_model=KnowledgeOut)
def create_knowledge(
    payload: KnowledgeIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> KnowledgeDocument:
    doc = KnowledgeDocument(workspace_id=user.workspace_id, **payload.model_dump())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@knowledge_router.delete("/{doc_id}", status_code=204)
def delete_knowledge(
    doc_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    doc = (
        db.query(KnowledgeDocument)
        .filter(KnowledgeDocument.id == doc_id, KnowledgeDocument.workspace_id == user.workspace_id)
        .first()
    )
    if doc:
        db.delete(doc)
        db.commit()
