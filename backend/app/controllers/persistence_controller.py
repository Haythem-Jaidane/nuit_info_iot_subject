from __future__ import annotations

import logging

from fastapi import HTTPException, Response
from sqlalchemy.exc import IntegrityError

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
from ..services.chat_service import ChatNotConfiguredError
from ..services.chat_session_service import ChatSessionService
from ..services.people_service import PeopleService
from ..services.runtime import TwinRuntime
from ..services.twin_session_service import TwinSessionService

logger = logging.getLogger(__name__)


class PersistenceController:
    def __init__(self, runtime: TwinRuntime) -> None:
        self.runtime = runtime
        self.people_service = PeopleService(runtime.database.sessions)
        self.sessions_service = TwinSessionService(runtime.database.sessions)
        self.chat_sessions_service = ChatSessionService(runtime.database.sessions, runtime.chat)

    async def list_people(self) -> list[Person]:
        return await self.people_service.list()

    async def get_person(self, person_id: str) -> Person:
        person = await self.people_service.get(person_id)
        if person is None:
            raise HTTPException(status_code=404, detail="Person not found")
        return person

    async def create_person(self, payload: PersonCreate) -> Person:
        try:
            person = await self.people_service.create(payload)
        except IntegrityError as exc:
            raise HTTPException(status_code=409, detail="A person with that id already exists") from exc
        self.runtime.add_person(person)
        return person

    async def update_person(self, person_id: str, payload: PersonUpdate) -> Person:
        person = await self.people_service.update(person_id, payload)
        if person is None:
            raise HTTPException(status_code=404, detail="Person not found")
        self.runtime.add_person(person)
        return person

    async def delete_person(self, person_id: str) -> Response:
        deleted = await self.people_service.delete(person_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Person not found")
        self.runtime.remove_person(person_id)
        return Response(status_code=204)

    async def list_sessions(self, person_id: str | None = None) -> list[TwinSessionRead]:
        return await self.sessions_service.list(person_id)

    async def get_session(self, session_id: str) -> TwinSessionRead:
        record = await self.sessions_service.get(session_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return record

    async def create_session(self, payload: TwinSessionCreate) -> TwinSessionRead:
        record = await self.sessions_service.create(payload)
        if record is None:
            raise HTTPException(status_code=404, detail="Person not found")
        return record

    async def update_session(self, session_id: str, payload: TwinSessionUpdate) -> TwinSessionRead:
        record = await self.sessions_service.update(session_id, payload)
        if record is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return record

    async def delete_session(self, session_id: str) -> Response:
        if not await self.sessions_service.delete(session_id):
            raise HTTPException(status_code=404, detail="Session not found")
        return Response(status_code=204)

    async def list_chat_sessions(self, person_id: str | None = None) -> list[ChatSessionRead]:
        return await self.chat_sessions_service.list(person_id)

    async def get_chat_session(self, session_id: str) -> ChatSessionRead:
        record = await self.chat_sessions_service.get(session_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Chat session not found")
        return record

    async def create_chat_session(self, payload: ChatSessionCreate) -> ChatSessionRead:
        record = await self.chat_sessions_service.create(payload)
        if record is None:
            raise HTTPException(status_code=404, detail="Person not found")
        return record

    async def update_chat_session(self, session_id: str, payload: ChatSessionUpdate) -> ChatSessionRead:
        record = await self.chat_sessions_service.update(session_id, payload)
        if record is None:
            raise HTTPException(status_code=404, detail="Chat session not found")
        return record

    async def delete_chat_session(self, session_id: str) -> Response:
        if not await self.chat_sessions_service.delete(session_id):
            raise HTTPException(status_code=404, detail="Chat session not found")
        return Response(status_code=204)

    async def add_chat_message(self, session_id: str, payload: ChatMessageCreate) -> ChatSessionRead:
        try:
            record = await self.chat_sessions_service.send(session_id, payload)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown person: {exc.args[0]}") from exc
        except ChatNotConfiguredError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Persisted chat completion failed")
            status_code = getattr(exc, "status_code", None)
            if status_code == 503 or "ServiceUnavailableError" in type(exc).__name__ or "UNAVAILABLE" in str(exc):
                raise HTTPException(
                    status_code=503,
                    detail="The configured LiteLLM provider is temporarily unavailable; retry shortly.",
                ) from exc
            raise HTTPException(status_code=502, detail="The configured LiteLLM provider could not answer.") from exc
        if record is None:
            raise HTTPException(status_code=404, detail="Chat session not found")
        return record
