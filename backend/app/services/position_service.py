from __future__ import annotations

import threading
import hashlib
from datetime import datetime, timezone
from typing import Awaitable, Callable

from ..models import Person, PersonPosition, PositionPoint, PositionUpdate


class PositionStore:
    def __init__(self, positions: list[PersonPosition]) -> None:
        self._positions = {position.person_id: position for position in positions}
        self._lock = threading.Lock()

    def all(self) -> list[PersonPosition]:
        with self._lock:
            return list(self._positions.values())

    def get(self, person_id: str) -> PersonPosition | None:
        with self._lock:
            return self._positions.get(person_id)

    def upsert(self, position: PersonPosition) -> bool:
        with self._lock:
            current = self._positions.get(position.person_id)
            if current and position.updated_at <= current.updated_at:
                return False
            self._positions[position.person_id] = position
            return True

    def remove(self, person_id: str) -> None:
        with self._lock:
            self._positions.pop(person_id, None)


class PositionService:
    def __init__(
        self,
        positions: list[PersonPosition],
        people: dict[str, Person],
        publish: Callable[[PersonPosition], None],
        broadcast: Callable[[PersonPosition], Awaitable[None]],
    ) -> None:
        self.store = PositionStore(positions)
        self.people = people
        self.anchors = {position.person_id: (position.latitude, position.longitude) for position in positions}
        self._publish = publish
        self._broadcast = broadcast

    def all(self) -> list[PersonPosition]:
        return self.store.all()

    def get(self, person_id: str) -> PersonPosition | None:
        return self.store.get(person_id)

    def register_person(self, person: Person) -> PersonPosition:
        """Give a newly-created person a stable Earth relay for the live map."""
        digest = hashlib.sha256(person.id.encode("utf-8")).digest()
        latitude = int.from_bytes(digest[:4], "big") / (2**32) * 140 - 70
        longitude = int.from_bytes(digest[4:8], "big") / (2**32) * 340 - 170
        position = PersonPosition(
            person_id=person.id,
            person_name=person.name,
            call_sign=person.call_sign,
            realm="Earth",
            body="Earth",
            label=person.origin,
            latitude=latitude,
            longitude=longitude,
            status="standing by · simulation start",
            heading=0,
            speed_kmh=0,
            updated_at=datetime.now(timezone.utc).isoformat(),
            trail=[],
        )
        self.store.upsert(position)
        self.anchors[person.id] = (latitude, longitude)
        return position

    def upsert(self, position: PersonPosition) -> bool:
        return self.store.upsert(position)

    def remove(self, person_id: str) -> None:
        self.store.remove(person_id)
        self.anchors.pop(person_id, None)

    async def update(self, payload: PositionUpdate) -> PersonPosition:
        person = self.people.get(payload.person_id)
        if person is None:
            raise KeyError(payload.person_id)
        current = self.store.get(payload.person_id)
        trail = (
            []
            if current is None
            else [*current.trail, PositionPoint(latitude=current.latitude, longitude=current.longitude, recorded_at=current.updated_at)][-24:]
        )
        position = PersonPosition(
            person_id=person.id,
            person_name=person.name,
            call_sign=person.call_sign,
            realm=payload.realm,
            body=payload.body,
            label=payload.label,
            latitude=payload.latitude,
            longitude=payload.longitude,
            status=payload.status,
            heading=payload.heading,
            speed_kmh=payload.speed_kmh,
            updated_at=datetime.now(timezone.utc).isoformat(),
            trail=trail,
        )
        self.store.upsert(position)
        self.anchors[payload.person_id] = (payload.latitude, payload.longitude)
        self._publish(position)
        await self._broadcast(position)
        return position
