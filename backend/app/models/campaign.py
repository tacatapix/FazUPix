from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Campaign(Base):
    """Campanha Click-to-WhatsApp.

    Gera links wa.me com tracking UTM e mensagem pré-preenchida. Também serve para
    disparos em massa de template messages (broadcast).
    """

    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(primary_key=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    channel: Mapped[str] = mapped_column(String(50), default="click_to_whatsapp")
    prefilled_message: Mapped[str] = mapped_column(String(1000), default="")
    template_name: Mapped[str | None] = mapped_column(String(200))
    target_phone: Mapped[str | None] = mapped_column(String(32))
    utm: Mapped[dict] = mapped_column(JSON, default=dict)
    stats: Mapped[dict] = mapped_column(
        JSON, default=lambda: {"clicks": 0, "conversations_started": 0, "sent": 0, "delivered": 0}
    )
    short_code: Mapped[str] = mapped_column(String(16), unique=True, index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    sent_count: Mapped[int] = mapped_column(Integer, default=0)

    workspace = relationship("Workspace", back_populates="campaigns")
