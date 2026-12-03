from __future__ import annotations

import threading
from datetime import datetime, timezone
from typing import Awaitable, Callable
from uuid import uuid4

from ..models import EventCreate, Person, TimelineEvent


class EventStore:
    def __init__(self, events: list[TimelineEvent]) -> None:
        self._events = {event.id: event for event in events}
        self._lock = threading.Lock()

    def all(self) -> list[TimelineEvent]:
        with self._lock:
            return sorted(self._events.values(), key=lambda event: (event.year, event.date))

    def add(self, event: TimelineEvent) -> bool:
        with self._lock:
            if event.id in self._events:
                return False
            self._events[event.id] = event
            return True


class EventService:
    def __init__(
        self,
        events: list[TimelineEvent],
        people: dict[str, Person],
        publish: Callable[[TimelineEvent], None],
        broadcast: Callable[[TimelineEvent], Awaitable[None]],
    ) -> None:
        self.store = EventStore(events)
        self.people = people
        self._publish = publish
        self._broadcast = broadcast

    def all(self) -> list[TimelineEvent]:
        return self.store.all()

    def filter(
        self,
        from_year: int,
        to_year: int,
        person_id: str | None = None,
        realm: str | None = None,
        query: str | None = None,
    ) -> list[TimelineEvent]:
        events = [event for event in self.all() if from_year <= event.year <= to_year]
        if person_id:
            events = [event for event in events if event.person_id == person_id]
        if realm:
            events = [event for event in events if event.location.realm.lower() == realm.lower()]
        if query:
            needle = query.lower()
            events = [
                event
                for event in events
                if needle
                in " ".join(
                    [event.person_name, event.title, event.achievement, event.location.label, event.location.body, *event.tags]
                ).lower()
            ]
        return events

    async def create(self, payload: EventCreate) -> TimelineEvent:
        person = self.people.get(payload.person_id)
        if person is None:
            raise KeyError(payload.person_id)
        now = datetime.now(timezone.utc)
        event = TimelineEvent(
            id=f"evt-live-{uuid4().hex[:10]}",
            year=payload.year,
            date=now.date().isoformat(),
            person_id=payload.person_id,
            person_name=person.name,
            title=payload.title,
            achievement=payload.achievement,
            summary=payload.summary,
            impact=payload.impact,
            location=payload.location,
            category=payload.category,
            tags=payload.tags,
            source="mqtt-live",
            created_at=now.isoformat(),
        )
        self.store.add(event)
        self._publish(event)
        await self._broadcast(event)
        return event

    async def add_external(self, event: TimelineEvent) -> bool:
        """Store, publish, and broadcast a scraped event unless its ID already exists."""
        if not self.store.add(event):
            return False
        self._publish(event)
        await self._broadcast(event)
        return True
