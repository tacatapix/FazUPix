"""WebSocket broker simples por workspace para atualizar inbox em tempo real."""

from __future__ import annotations

import asyncio
import json
from collections import defaultdict
from typing import Any

from fastapi import WebSocket


class WSManager:
    def __init__(self) -> None:
        self._connections: dict[int, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, workspace_id: int, ws: WebSocket) -> None:
        await ws.accept()
        async with self._lock:
            self._connections[workspace_id].add(ws)

    async def disconnect(self, workspace_id: int, ws: WebSocket) -> None:
        async with self._lock:
            self._connections[workspace_id].discard(ws)

    async def broadcast(self, workspace_id: int, event: str, payload: Any) -> None:
        dead: list[WebSocket] = []
        data = json.dumps({"event": event, "data": payload}, default=str)
        for ws in list(self._connections.get(workspace_id, [])):
            try:
                await ws.send_text(data)
            except Exception:
                dead.append(ws)
        if dead:
            async with self._lock:
                for ws in dead:
                    self._connections[workspace_id].discard(ws)


ws_manager = WSManager()
