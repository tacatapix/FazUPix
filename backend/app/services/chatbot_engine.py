"""Engine de execução de chatbots visuais.

Fluxo é um grafo: nodes + edges. Tipos suportados de node:
- start: ponto de partida
- message: envia texto ao contato e avança
- question: envia texto, aguarda resposta do contato, salva em `save_as`
- condition: bifurca baseado em valor de contexto (cmp: eq, contains)
- ai_agent: invoca a IA com o prompt e salva a resposta
- end: encerra o fluxo

O próximo node é definido pela primeira edge que sai do node atual
(edges podem ter `condition` para bifurcação).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from app.services.openai_agent import generate_reply

log = logging.getLogger(__name__)


@dataclass
class BotStep:
    text_to_send: str | None = None
    wait_for_user: bool = False
    finished: bool = False
    next_node: str | None = None


def _find_node(flow: dict, node_id: str) -> dict | None:
    for n in flow.get("nodes", []):
        if n.get("id") == node_id:
            return n
    return None


def _next_node(flow: dict, from_id: str, context: dict) -> str | None:
    edges = [e for e in flow.get("edges", []) if e.get("from") == from_id]
    for edge in edges:
        cond = edge.get("condition")
        if not cond:
            return edge.get("to")
        var = context.get(cond.get("var", ""))
        op = cond.get("op", "eq")
        val = cond.get("value")
        if op == "eq" and str(var) == str(val):
            return edge.get("to")
        if op == "contains" and val and val.lower() in str(var or "").lower():
            return edge.get("to")
    # fallback: first edge
    return edges[0].get("to") if edges else None


def run_step(
    flow: dict, current_node_id: str, context: dict, user_input: str | None = None
) -> tuple[BotStep, str, dict]:
    """Executa um passo. Retorna (step, novo_node_id, novo_context)."""
    node = _find_node(flow, current_node_id)
    if not node:
        return BotStep(finished=True), current_node_id, context

    ntype = node.get("type")

    if ntype == "start":
        nxt = _next_node(flow, current_node_id, context)
        if nxt is None:
            return BotStep(finished=True), current_node_id, context
        return run_step(flow, nxt, context, user_input)

    if ntype == "message":
        text = _interpolate(node.get("text", ""), context)
        nxt = _next_node(flow, current_node_id, context)
        return (
            BotStep(text_to_send=text, next_node=nxt, finished=nxt is None),
            nxt or current_node_id,
            context,
        )

    if ntype == "question":
        if user_input is None:
            text = _interpolate(node.get("text", ""), context)
            return BotStep(text_to_send=text, wait_for_user=True), current_node_id, context
        save_as = node.get("save_as", "answer")
        context = {**context, save_as: user_input}
        nxt = _next_node(flow, current_node_id, context)
        if nxt:
            return run_step(flow, nxt, context, None)
        return BotStep(finished=True), current_node_id, context

    if ntype == "condition":
        nxt = _next_node(flow, current_node_id, context)
        if nxt:
            return run_step(flow, nxt, context, user_input)
        return BotStep(finished=True), current_node_id, context

    if ntype == "ai_agent":
        system = node.get("system_prompt") or None
        prompt = user_input or _interpolate(node.get("text", "Como posso ajudar?"), context)
        reply = generate_reply(prompt, system_prompt=system)
        nxt = _find_node(flow, current_node_id).get("next") if False else _next_node(flow, current_node_id, context)
        return (
            BotStep(text_to_send=reply, next_node=nxt, finished=nxt is None),
            nxt or current_node_id,
            context,
        )

    if ntype == "end":
        return BotStep(finished=True), current_node_id, context

    log.warning("Unknown node type: %s", ntype)
    return BotStep(finished=True), current_node_id, context


def _interpolate(text: str, context: dict) -> str:
    out = text
    for k, v in context.items():
        out = out.replace("{{" + k + "}}", str(v))
    return out


def default_flow() -> dict[str, Any]:
    """Fluxo padrão de demonstração."""
    return {
        "nodes": [
            {"id": "start", "type": "start"},
            {
                "id": "greet",
                "type": "message",
                "text": "Olá! 👋 Bem-vindo(a) ao nosso atendimento.",
            },
            {"id": "ask_name", "type": "question", "text": "Qual é o seu nome?", "save_as": "name"},
            {
                "id": "ask_issue",
                "type": "question",
                "text": "Prazer, {{name}}! Sobre o que gostaria de falar hoje?",
                "save_as": "issue",
            },
            {
                "id": "ai",
                "type": "ai_agent",
                "system_prompt": "Você é um atendente virtual. Responda à dúvida com base nas informações disponíveis.",
            },
            {"id": "end", "type": "end"},
        ],
        "edges": [
            {"from": "start", "to": "greet"},
            {"from": "greet", "to": "ask_name"},
            {"from": "ask_name", "to": "ask_issue"},
            {"from": "ask_issue", "to": "ai"},
            {"from": "ai", "to": "end"},
        ],
    }
