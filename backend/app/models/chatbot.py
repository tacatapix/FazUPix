from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Chatbot(Base):
    """Construtor visual de fluxos sem código.

    O campo `flow` armazena os nós e arestas do editor visual:
    {
      "nodes": [
        {"id": "start", "type": "start"},
        {"id": "n1", "type": "message", "text": "Olá! Como posso ajudar?"},
        {"id": "n2", "type": "question", "text": "Qual seu nome?", "save_as": "name"},
        {"id": "n3", "type": "ai_agent", "system_prompt": "..."},
        {"id": "n4", "type": "end"}
      ],
      "edges": [{"from": "start", "to": "n1"}, ...]
    }
    """

    __tablename__ = "chatbots"

    id: Mapped[int] = mapped_column(primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500))
    trigger_keyword: Mapped[str | None] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    flow: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    workspace = relationship("Workspace", back_populates="chatbots")
    runs = relationship("ChatbotRun", back_populates="chatbot", cascade="all,delete")


class ChatbotRun(Base):
    """Estado de execução de um bot em uma conversa."""

    __tablename__ = "chatbot_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    chatbot_id: Mapped[int] = mapped_column(ForeignKey("chatbots.id", ondelete="CASCADE"))
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"))
    current_node: Mapped[str] = mapped_column(String(100), default="start")
    context: Mapped[dict] = mapped_column(JSON, default=dict)
    finished: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    chatbot = relationship("Chatbot", back_populates="runs")
