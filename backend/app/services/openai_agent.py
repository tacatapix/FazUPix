"""Agente de IA usando OpenAI.

Se `OPENAI_API_KEY` não estiver configurado, usa um fallback baseado em regras
simples para que o produto funcione em modo dev sem chave.
"""

from __future__ import annotations

import logging
from typing import Any

from app.core.config import settings

log = logging.getLogger(__name__)

try:
    from openai import OpenAI

    _client: OpenAI | None = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
except Exception:  # pragma: no cover
    _client = None


DEFAULT_SYSTEM_PROMPT = (
    "Você é um assistente de atendimento ao cliente amigável, objetivo e prestativo. "
    "Responda sempre em português do Brasil, de forma curta (até 3 frases), e pergunte "
    "pelo que o cliente precisa se não estiver claro."
)


def _fallback_reply(user_message: str) -> str:
    msg = user_message.lower()
    if any(w in msg for w in ["oi", "ola", "olá", "bom dia", "boa tarde", "boa noite"]):
        return "Olá! Sou o assistente virtual. Como posso te ajudar hoje?"
    if "preço" in msg or "preco" in msg or "valor" in msg:
        return "Nossos planos começam em R$ 99/mês. Quer que eu te envie detalhes?"
    if "humano" in msg or "atendente" in msg:
        return "Claro! Vou transferir você para um de nossos atendentes."
    return "Entendi sua mensagem. Um atendente vai complementar a resposta em instantes."


def generate_reply(
    user_message: str,
    system_prompt: str | None = None,
    history: list[dict[str, str]] | None = None,
    knowledge: list[str] | None = None,
) -> str:
    if _client is None:
        return _fallback_reply(user_message)

    system = system_prompt or DEFAULT_SYSTEM_PROMPT
    if knowledge:
        system += "\n\nBase de conhecimento:\n" + "\n---\n".join(knowledge[:5])

    messages: list[dict[str, Any]] = [{"role": "system", "content": system}]
    if history:
        messages.extend(history[-10:])
    messages.append({"role": "user", "content": user_message})

    try:
        resp = _client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            temperature=0.5,
            max_tokens=400,
        )
        return (resp.choices[0].message.content or "").strip() or _fallback_reply(user_message)
    except Exception as e:  # pragma: no cover
        log.warning("OpenAI error, using fallback: %s", e)
        return _fallback_reply(user_message)


def summarize_conversation(messages: list[dict[str, str]]) -> str:
    if not messages:
        return "Conversa vazia."
    if _client is None:
        return f"Conversa com {len(messages)} mensagens. Último: {messages[-1].get('content', '')[:120]}"
    text = "\n".join(f"{m['role']}: {m['content']}" for m in messages[-30:])
    try:
        resp = _client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Resuma a conversa abaixo em até 4 tópicos, destacando a dúvida "
                        "principal e o estado atual do atendimento. Português do Brasil."
                    ),
                },
                {"role": "user", "content": text},
            ],
            temperature=0.3,
            max_tokens=250,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:  # pragma: no cover
        log.warning("OpenAI summarize error: %s", e)
        return f"Conversa com {len(messages)} mensagens."


def suggest_reply(messages: list[dict[str, str]]) -> str:
    if _client is None:
        return "Obrigado pelo contato! Em que posso ajudar?"
    text = "\n".join(f"{m['role']}: {m['content']}" for m in messages[-10:])
    try:
        resp = _client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Você é um copiloto para atendentes. Gere UMA sugestão curta de "
                        "resposta (até 2 frases) para o último cliente, em português do Brasil. "
                        "Responda apenas com o texto da mensagem, sem aspas."
                    ),
                },
                {"role": "user", "content": text},
            ],
            temperature=0.6,
            max_tokens=160,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:  # pragma: no cover
        log.warning("OpenAI suggest error: %s", e)
        return "Obrigado pelo contato! Em que posso ajudar?"
