from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Workspace(Base):
    __tablename__ = "workspaces"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    whatsapp_phone_id: Mapped[str | None] = mapped_column(String(100))
    whatsapp_token: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    users = relationship("User", back_populates="workspace", cascade="all,delete")
    contacts = relationship("Contact", back_populates="workspace", cascade="all,delete")
    conversations = relationship("Conversation", back_populates="workspace", cascade="all,delete")
    chatbots = relationship("Chatbot", back_populates="workspace", cascade="all,delete")
    campaigns = relationship("Campaign", back_populates="workspace", cascade="all,delete")
    knowledge_documents = relationship(
        "KnowledgeDocument", back_populates="workspace", cascade="all,delete"
    )
