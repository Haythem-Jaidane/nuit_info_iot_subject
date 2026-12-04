from __future__ import annotations

from fastapi import APIRouter, Query, Response

from ..controllers.persistence_controller import PersistenceController
from ..models import (
    ChatMessageCreate,
    ChatSessionCreate,
    ChatSessionRead,
    ChatSessionUpdate,
    Person,
    PersonCreate,
    PersonUpdate,
    TwinSessionCreate,
    TwinSessionRead,
    TwinSessionUpdate,
)


def create_persistence_router(controller: PersistenceController) -> APIRouter:
    router = APIRouter()
    router.add_api_route("/api/people", controller.list_people, methods=["GET"], response_model=list[Person])
    router.add_api_route(
        "/api/people", controller.create_person, methods=["POST"], response_model=Person, status_code=201
    )
    router.add_api_route(
        "/api/people/{person_id}", controller.get_person, methods=["GET"], response_model=Person
    )
    router.add_api_route(
        "/api/people/{person_id}", controller.update_person, methods=["PATCH"], response_model=Person
    )
    router.add_api_route(
        "/api/people/{person_id}", controller.delete_person, methods=["DELETE"], response_class=Response, status_code=204
    )

    async def list_sessions(person_id: str | None = Query(default=None)) -> list[TwinSessionRead]:
        return await controller.list_sessions(person_id)

    router.add_api_route("/api/sessions", list_sessions, methods=["GET"], response_model=list[TwinSessionRead])
    router.add_api_route(
        "/api/sessions", controller.create_session, methods=["POST"], response_model=TwinSessionRead, status_code=201
    )
    router.add_api_route(
        "/api/sessions/{session_id}", controller.get_session, methods=["GET"], response_model=TwinSessionRead
    )
    router.add_api_route(
        "/api/sessions/{session_id}", controller.update_session, methods=["PATCH"], response_model=TwinSessionRead
    )
    router.add_api_route(
        "/api/sessions/{session_id}", controller.delete_session, methods=["DELETE"], response_class=Response, status_code=204
    )

    async def list_chat_sessions(person_id: str | None = Query(default=None)) -> list[ChatSessionRead]:
        return await controller.list_chat_sessions(person_id)

    router.add_api_route(
        "/api/chat/sessions", list_chat_sessions, methods=["GET"], response_model=list[ChatSessionRead]
    )
    router.add_api_route(
        "/api/chat/sessions",
        controller.create_chat_session,
        methods=["POST"],
        response_model=ChatSessionRead,
        status_code=201,
    )
    router.add_api_route(
        "/api/chat/sessions/{session_id}",
        controller.get_chat_session,
        methods=["GET"],
        response_model=ChatSessionRead,
    )
    router.add_api_route(
        "/api/chat/sessions/{session_id}",
        controller.update_chat_session,
        methods=["PATCH"],
        response_model=ChatSessionRead,
    )
    router.add_api_route(
        "/api/chat/sessions/{session_id}",
        controller.delete_chat_session,
        methods=["DELETE"],
        response_class=Response,
        status_code=204,
    )
    router.add_api_route(
        "/api/chat/sessions/{session_id}/messages",
        controller.add_chat_message,
        methods=["POST"],
        response_model=ChatSessionRead,
    )
    return router
