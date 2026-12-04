from __future__ import annotations

import re
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from ..models import Person, PersonCreate, PersonUpdate
from .database import PersonRecord, person_model, person_record


class PeopleService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession]) -> None:
        self.sessions = sessions

    async def list(self) -> list[Person]:
        async with self.sessions() as session:
            records = (await session.scalars(select(PersonRecord).order_by(PersonRecord.id))).all()
            return [person_model(record) for record in records]

    async def get(self, person_id: str) -> Person | None:
        async with self.sessions() as session:
            record = await session.get(PersonRecord, person_id)
            return person_model(record) if record else None

    async def create(self, payload: PersonCreate) -> Person:
        person_id = payload.id or self._new_id(payload.name)
        person = Person(id=person_id, **payload.model_dump(exclude={"id"}))
        async with self.sessions() as session:
            record = person_record(person)
            session.add(record)
            await session.commit()
            await session.refresh(record)
            return person_model(record)

    async def update(self, person_id: str, payload: PersonUpdate) -> Person | None:
        async with self.sessions() as session:
            record = await session.get(PersonRecord, person_id)
            if record is None:
                return None
            for key, value in payload.model_dump(exclude_unset=True, exclude_none=True).items():
                setattr(record, key, value)
            await session.commit()
            await session.refresh(record)
            return person_model(record)

    async def delete(self, person_id: str) -> bool:
        async with self.sessions() as session:
            record = await session.get(PersonRecord, person_id)
            if record is None:
                return False
            await session.delete(record)
            await session.commit()
            return True

    @staticmethod
    def _new_id(name: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "person"
        return f"{slug[:70]}-{uuid4().hex[:8]}"
