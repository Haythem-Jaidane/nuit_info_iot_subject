from __future__ import annotations

import threading
from datetime import datetime, timezone

from ..models import Person, PersonTelemetry


class TelemetryStore:
    def __init__(self, telemetry: list[PersonTelemetry]) -> None:
        self._telemetry = {item.person_id: item for item in telemetry}
        self._lock = threading.Lock()

    def all(self) -> list[PersonTelemetry]:
        with self._lock:
            return list(self._telemetry.values())

    def get(self, person_id: str) -> PersonTelemetry | None:
        with self._lock:
            return self._telemetry.get(person_id)

    def upsert(self, telemetry: PersonTelemetry) -> bool:
        with self._lock:
            current = self._telemetry.get(telemetry.person_id)
            if current and telemetry.updated_at <= current.updated_at:
                return False
            self._telemetry[telemetry.person_id] = telemetry
            return True

    def remove(self, person_id: str) -> None:
        with self._lock:
            self._telemetry.pop(person_id, None)


class TelemetryService:
    def __init__(self, initial: list[PersonTelemetry]) -> None:
        self.store = TelemetryStore(initial)

    def all(self) -> list[PersonTelemetry]:
        return self.store.all()

    def upsert(self, telemetry: PersonTelemetry) -> bool:
        return self.store.upsert(telemetry)

    def register_person(self, person: Person) -> PersonTelemetry:
        telemetry = PersonTelemetry(
            person_id=person.id,
            person_name=person.name,
            call_sign=person.call_sign,
            heartbeat_bpm=68,
            brain_status="STANDBY",
            brain_load=50,
            oxygen_pct=98.0,
            signal_quality=90,
            egg_trace=[],
            updated_at=datetime.now(timezone.utc).isoformat(),
        )
        self.store.upsert(telemetry)
        return telemetry

    def remove(self, person_id: str) -> None:
        self.store.remove(person_id)
