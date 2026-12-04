from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import selectinload

from ..models import (
    ChatMessageCreate,
    ChatMessageRead,
    ChatRequest,
    ChatSessionCreate,
    ChatSessionRead,
    ChatSessionUpdate,
)
from .database import ChatMessageRecord, ChatSessionRecord, PersonRecord


class ChatSessionService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], chat_service: object) -> None:
        self.sessions = sessions
        self.chat_service = chat_service

    async def list(self, person_id: str | None = None) -> list[ChatSessionRead]:
        query = select(ChatSessionRecord).options(selectinload(ChatSessionRecord.messages))
        if person_id:
            query = query.where(ChatSessionRecord.person_id == person_id)
        query = query.order_by(ChatSessionRecord.updated_at.desc())
        async with self.sessions() as session:
            records = (await session.scalars(query)).all()
            return [self._read(record) for record in records]

    async def get(self, session_id: str) -> ChatSessionRead | None:
        async with self.sessions() as session:
            record = await session.scalar(
                select(ChatSessionRecord)
                .options(selectinload(ChatSessionRecord.messages))
                .where(ChatSessionRecord.id == session_id)
            )
            return self._read(record) if record else None

    async def create(self, payload: ChatSessionCreate) -> ChatSessionRead | None:
        now = datetime.now(timezone.utc)
        async with self.sessions() as session:
            if payload.person_id and await session.get(PersonRecord, payload.person_id) is None:
                return None
            record = ChatSessionRecord(
                id=uuid4().hex,
                person_id=payload.person_id,
                title=payload.title or "New chat",
                created_at=now,
                updated_at=now,
                messages=[],
            )
            session.add(record)
            await session.commit()
            await session.refresh(record)
            return self._read(record)

    async def update(self, session_id: str, payload: ChatSessionUpdate) -> ChatSessionRead | None:
        async with self.sessions() as session:
            record = await session.scalar(
                select(ChatSessionRecord)
                .options(selectinload(ChatSessionRecord.messages))
                .where(ChatSessionRecord.id == session_id)
            )
            if record is None:
                return None
            record.title = payload.title
            record.updated_at = datetime.now(timezone.utc)
            await session.commit()
            return self._read(record)

    async def delete(self, session_id: str) -> bool:
        async with self.sessions() as session:
            record = await session.get(ChatSessionRecord, session_id)
            if record is None:
                return False
            await session.delete(record)
            await session.commit()
            return True

    async def send(self, session_id: str, payload: ChatMessageCreate) -> ChatSessionRead | None:
        async with self.sessions() as session:
            record = await session.scalar(
                select(ChatSessionRecord)
                .options(selectinload(ChatSessionRecord.messages))
                .where(ChatSessionRecord.id == session_id)
            )
            if record is None:
                return None

            from ..models import ChatHistoryMessage

            history = [
                ChatHistoryMessage(role=message.role, content=message.content)
                for message in record.messages[-12:]
            ]
            response = await self.chat_service.ask(
                ChatRequest(
                    message=payload.message,
                    history=history,
                    person_id=record.person_id,
                    year=payload.year,
                    month=payload.month,
                )
            )
            now = datetime.now(timezone.utc)
            record.messages.extend(
                [
                    ChatMessageRecord(
                        id=uuid4().hex,
                        role="user",
                        content=payload.message,
                        created_at=now,
                    ),
                    ChatMessageRecord(
                        id=uuid4().hex,
                        role="assistant",
                        content=response.answer,
                        created_at=now,
                    ),
                ]
            )
            if record.title == "New chat":
                record.title = payload.message.strip().replace("\n", " ")[:80] or "New chat"
            record.updated_at = now
            await session.commit()
            await session.refresh(record)
            return self._read(record)

    @staticmethod
    def _read(record: ChatSessionRecord) -> ChatSessionRead:
        return ChatSessionRead(
            id=record.id,
            person_id=record.person_id,
            title=record.title,
            created_at=record.created_at,
            updated_at=record.updated_at,
            messages=[
                ChatMessageRead(
                    id=message.id,
                    role=message.role,
                    content=message.content,
                    created_at=message.created_at,
                )
                for message in record.messages
            ],
        )
