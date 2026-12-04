from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from ..models import TwinSessionCreate, TwinSessionRead, TwinSessionUpdate
from .database import PersonRecord, TwinSessionRecord


class TwinSessionService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession]) -> None:
        self.sessions = sessions

    async def list(self, person_id: str | None = None) -> list[TwinSessionRead]:
        query = select(TwinSessionRecord).order_by(TwinSessionRecord.started_at.desc())
        if person_id:
            query = query.where(TwinSessionRecord.person_id == person_id)
        async with self.sessions() as session:
            records = (await session.scalars(query)).all()
            return [self._read(record) for record in records]

    async def get(self, session_id: str) -> TwinSessionRead | None:
        async with self.sessions() as session:
            record = await session.get(TwinSessionRecord, session_id)
            return self._read(record) if record else None

    async def create(self, payload: TwinSessionCreate) -> TwinSessionRead | None:
        now = datetime.now(timezone.utc)
        async with self.sessions() as session:
            person = await session.get(PersonRecord, payload.person_id)
            if person is None:
                return None
            record = TwinSessionRecord(
                id=uuid4().hex,
                person_id=payload.person_id,
                title=payload.title,
                description=payload.description,
                status="active",
                started_at=now,
                updated_at=now,
                ended_at=None,
            )
            session.add(record)
            await session.commit()
            await session.refresh(record)
            return self._read(record)

    async def update(self, session_id: str, payload: TwinSessionUpdate) -> TwinSessionRead | None:
        now = datetime.now(timezone.utc)
        async with self.sessions() as session:
            record = await session.get(TwinSessionRecord, session_id)
            if record is None:
                return None
            changes = payload.model_dump(exclude_unset=True, exclude_none=True)
            for key, value in changes.items():
                setattr(record, key, value)
            if changes.get("status") == "completed":
                record.ended_at = now
            elif changes.get("status") in {"active", "paused"}:
                record.ended_at = None
            record.updated_at = now
            await session.commit()
            await session.refresh(record)
            return self._read(record)

    async def delete(self, session_id: str) -> bool:
        async with self.sessions() as session:
            record = await session.get(TwinSessionRecord, session_id)
            if record is None:
                return False
            await session.delete(record)
            await session.commit()
            return True

    @staticmethod
    def _read(record: TwinSessionRecord) -> TwinSessionRead:
        return TwinSessionRead(
            id=record.id,
            person_id=record.person_id,
            title=record.title,
            description=record.description,
            status=record.status,
            started_at=record.started_at,
            updated_at=record.updated_at,
            ended_at=record.ended_at,
        )
