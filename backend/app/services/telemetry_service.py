from __future__ import annotations

import threading

from ..models import PersonTelemetry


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


class TelemetryService:
    def __init__(self, initial: list[PersonTelemetry]) -> None:
        self.store = TelemetryStore(initial)

    def all(self) -> list[PersonTelemetry]:
        return self.store.all()

    def upsert(self, telemetry: PersonTelemetry) -> bool:
        return self.store.upsert(telemetry)
