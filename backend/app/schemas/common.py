from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, EmailStr


class ContactIn(BaseModel):
    phone: str
    name: str | None = None
    email: str | None = None
    tags: list[str] = []
    attributes: dict[str, Any] = {}


class ContactOut(ContactIn):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MessageIn(BaseModel):
    body: str
    media_url: str | None = None


class MessageOut(BaseModel):
    id: int
    direction: str
    body: str
    media_url: str | None
    status: str
    sender: str
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationOut(BaseModel):
    id: int
    contact_id: int
    status: str
    subject: str | None
    assigned_agent_id: int | None
    last_message_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationWithContactOut(ConversationOut):
    contact: ContactOut
    unread_count: int = 0


class ChatbotIn(BaseModel):
    name: str
    description: str | None = None
    trigger_keyword: str | None = None
    is_active: bool = True
    is_default: bool = False
    flow: dict[str, Any] = {}


class ChatbotOut(ChatbotIn):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CampaignIn(BaseModel):
    name: str
    channel: str = "click_to_whatsapp"
    prefilled_message: str = ""
    template_name: str | None = None
    target_phone: str | None = None
    utm: dict[str, Any] = {}


class CampaignOut(CampaignIn):
    id: int
    short_code: str
    stats: dict[str, Any]
    sent_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class KnowledgeIn(BaseModel):
    title: str
    content: str


class KnowledgeOut(KnowledgeIn):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AIRequestIn(BaseModel):
    message: str
    system_prompt: str | None = None
    use_knowledge: bool = True


class AIReplyOut(BaseModel):
    reply: str


class CopilotSuggestionIn(BaseModel):
    conversation_id: int
    mode: str = "reply"  # reply | summarize | translate


class CopilotSuggestionOut(BaseModel):
    text: str


class CallIn(BaseModel):
    contact_id: int


class CallOut(BaseModel):
    id: int
    contact_id: int
    status: str
    duration_seconds: int
    started_at: datetime
    ended_at: datetime | None = None

    class Config:
        from_attributes = True


class TeamMemberOut(BaseModel):
    id: int
    email: EmailStr
    name: str
    role: str

    class Config:
        from_attributes = True


class TeamMemberIn(BaseModel):
    email: EmailStr
    name: str
    password: str
    role: str = "agent"


class DashboardStats(BaseModel):
    contacts: int
    conversations_open: int
    conversations_resolved: int
    messages_today: int
    chatbots_active: int
    campaigns: int
    calls_today: int
