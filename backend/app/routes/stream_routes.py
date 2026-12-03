from __future__ import annotations

from fastapi import APIRouter, WebSocket

from ..controllers.stream_controller import StreamController


def create_stream_router(controller: StreamController) -> APIRouter:
    router = APIRouter()

    @router.websocket("/ws/stream")
    async def stream(websocket: WebSocket) -> None:
        await controller.stream(websocket)

    return router
