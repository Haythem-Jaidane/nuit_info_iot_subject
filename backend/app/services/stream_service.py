from __future__ import annotations

import asyncio
from typing import Any

from fastapi import WebSocket

from ..models import PersonPosition, PersonTelemetry, TimelineEvent


class ConnectionManager:
    def __init__(self) -> None:
        self.connections: list[WebSocket] = []
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self.connections.append(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            if websocket in self.connections:
                self.connections.remove(websocket)

    async def broadcast(self, message: dict[str, Any]) -> None:
        async with self._lock:
            connections = list(self.connections)
        stale: list[WebSocket] = []
        for websocket in connections:
            try:
                await websocket.send_json(message)
            except Exception:
                stale.append(websocket)
        for websocket in stale:
            await self.disconnect(websocket)

    async def broadcast_event(self, event: TimelineEvent) -> None:
        await self.broadcast({"type": "timeline_event", "event": event.model_dump(mode="json")})

    async def broadcast_position(self, position: PersonPosition) -> None:
        await self.broadcast({"type": "person_position", "position": position.model_dump(mode="json")})

    async def broadcast_telemetry(self, telemetry: PersonTelemetry) -> None:
        await self.broadcast({"type": "person_telemetry", "telemetry": telemetry.model_dump(mode="json")})
