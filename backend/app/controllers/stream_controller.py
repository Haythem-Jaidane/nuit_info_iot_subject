from __future__ import annotations

from fastapi import WebSocket, WebSocketDisconnect

from ..services.runtime import TwinRuntime


class StreamController:
    def __init__(self, runtime: TwinRuntime) -> None:
        self.runtime = runtime

    async def stream(self, websocket: WebSocket) -> None:
        await self.runtime.connections.connect(websocket)
        await websocket.send_json(
            {
                "type": "snapshot",
                "events": [event.model_dump(mode="json") for event in self.runtime.events.all()],
                "positions": [position.model_dump(mode="json") for position in self.runtime.positions.all()],
                "telemetry": [item.model_dump(mode="json") for item in self.runtime.telemetry.all()],
            }
        )
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            await self.runtime.connections.disconnect(websocket)
        except Exception:
            await self.runtime.connections.disconnect(websocket)
