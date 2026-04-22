"""Cliente da Meta WhatsApp Business Cloud API.

Quando as credenciais não estão configuradas (modo dev), o cliente loga a chamada
e retorna um ID fake. Isso permite usar o painel end-to-end sem uma conta Meta.
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

import httpx

from app.core.config import settings

log = logging.getLogger(__name__)


class WhatsAppClient:
    def __init__(self, token: str | None = None, phone_id: str | None = None):
        self.token = token or settings.whatsapp_token
        self.phone_id = phone_id or settings.whatsapp_phone_id
        self.base_url = (
            f"https://graph.facebook.com/{settings.whatsapp_api_version}/{self.phone_id}"
        )

    @property
    def is_configured(self) -> bool:
        return bool(self.token and self.phone_id)

    async def send_text(self, to: str, body: str) -> dict[str, Any]:
        if not self.is_configured:
            fake_id = f"mock-{uuid.uuid4()}"
            log.warning("WhatsApp not configured — mock send to %s: %s", to, body[:80])
            return {"messages": [{"id": fake_id}], "mock": True}

        async with httpx.AsyncClient(timeout=20.0) as client:
            r = await client.post(
                f"{self.base_url}/messages",
                headers={"Authorization": f"Bearer {self.token}"},
                json={
                    "messaging_product": "whatsapp",
                    "to": to,
                    "type": "text",
                    "text": {"body": body},
                },
            )
            r.raise_for_status()
            return r.json()

    async def send_template(
        self, to: str, template_name: str, language: str = "pt_BR", components: list | None = None
    ) -> dict[str, Any]:
        if not self.is_configured:
            log.warning("WhatsApp not configured — mock template to %s", to)
            return {"messages": [{"id": f"mock-{uuid.uuid4()}"}], "mock": True}

        payload: dict[str, Any] = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "template",
            "template": {"name": template_name, "language": {"code": language}},
        }
        if components:
            payload["template"]["components"] = components

        async with httpx.AsyncClient(timeout=20.0) as client:
            r = await client.post(
                f"{self.base_url}/messages",
                headers={"Authorization": f"Bearer {self.token}"},
                json=payload,
            )
            r.raise_for_status()
            return r.json()

    async def initiate_call(self, to: str) -> dict[str, Any]:
        """Meta Calling API (beta). Requer aprovação específica na conta.

        Endpoint documentado: POST /{phone_id}/calls
        """
        if not self.is_configured:
            return {"call_id": f"mock-call-{uuid.uuid4()}", "mock": True}
        async with httpx.AsyncClient(timeout=20.0) as client:
            r = await client.post(
                f"{self.base_url}/calls",
                headers={"Authorization": f"Bearer {self.token}"},
                json={"messaging_product": "whatsapp", "to": to, "action": "connect"},
            )
            if r.status_code >= 400:
                log.warning("Call API returned %s: %s", r.status_code, r.text)
                return {"error": r.text, "status_code": r.status_code}
            return r.json()


whatsapp_client = WhatsAppClient()
