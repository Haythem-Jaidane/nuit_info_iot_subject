from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from ..models import MAX_YEAR, MIN_YEAR, Person, PersonPosition, TimelineEvent
from ..seed_data import PEOPLE, PEOPLE_BY_ID, POSITION_SEEDS, TELEMETRY_SEEDS
from .database import Database
from .event_service import EventService
from .chat_service import ChatService
from .event_knowledge_service import EventKnowledgeService
from .event_scraping_service import EventScrapingService
from .mqtt_service import MqttService
from .position_service import PositionService
from .simulation_service import SimulationService
from .stream_service import ConnectionManager
from .telemetry_service import TelemetryService
from .year_event_generation_service import YearEventGenerationService


class TwinRuntime:
    def __init__(self) -> None:
        self.connections = ConnectionManager()
        self.database = Database()
        self.people_by_id = dict(PEOPLE_BY_ID)
        self.telemetry = TelemetryService(TELEMETRY_SEEDS)
        self.positions = PositionService(POSITION_SEEDS, self.people_by_id, self._publish_position, self.connections.broadcast_position)
        self.events = EventService([], self.people_by_id, self._publish_event, self.connections.broadcast_event)
        self.mqtt = MqttService(self.events, self.positions, self.telemetry, self.connections)
        self.simulation = SimulationService(self.positions, self.telemetry, self.mqtt, self.connections)
        self.event_knowledge = EventKnowledgeService()
        self.chat = ChatService(
            self.events,
            self.people_by_id,
            self.positions,
            self.telemetry,
            self.event_knowledge,
        )
        self.year_event_generation = YearEventGenerationService(
            self.events,
            self.event_knowledge,
            self.chat.complete,
        )
        self.scraper = EventScrapingService(self.events)

    def _publish_event(self, event: TimelineEvent) -> None:
        self.mqtt.publish_event(event)

    def _publish_position(self, position: PersonPosition) -> None:
        self.mqtt.publish_position(position)

    def people(self) -> list[Person]:
        return list(self.people_by_id.values())

    async def initialize(self) -> None:
        people = await self.database.initialize(PEOPLE)
        self.people_by_id.clear()
        self.people_by_id.update((person.id, person) for person in people)
        existing_ids = set(self.people_by_id)
        for position in self.positions.all():
            if position.person_id not in existing_ids:
                self.positions.remove(position.person_id)
        for telemetry in self.telemetry.all():
            if telemetry.person_id not in existing_ids:
                self.telemetry.remove(telemetry.person_id)
        for person in people:
            self.add_person(person)

    def add_person(self, person: Person) -> None:
        self.people_by_id[person.id] = person
        position = self.positions.get(person.id)
        if position is not None:
            self.positions.upsert(
                position.model_copy(
                    update={
                        "person_name": person.name,
                        "call_sign": person.call_sign,
                        "updated_at": datetime.now(timezone.utc).isoformat(),
                    }
                )
            )
        else:
            self.positions.register_person(person)
        telemetry = self.telemetry.store.get(person.id)
        if telemetry is not None:
            self.telemetry.upsert(
                telemetry.model_copy(
                    update={
                        "person_name": person.name,
                        "call_sign": person.call_sign,
                        "updated_at": datetime.now(timezone.utc).isoformat(),
                    }
                )
            )
        else:
            self.telemetry.register_person(person)

    def remove_person(self, person_id: str) -> None:
        self.people_by_id.pop(person_id, None)
        self.positions.remove(person_id)
        self.telemetry.remove(person_id)

    def stats(self) -> dict[str, object]:
        events = self.events.all()
        realm_counts: dict[str, int] = {}
        category_counts: dict[str, int] = {}
        for event in events:
            realm_counts[event.location.realm] = realm_counts.get(event.location.realm, 0) + 1
            category_counts[event.category] = category_counts.get(event.category, 0) + 1
        return {
            "start_year": MIN_YEAR,
            "end_year": MAX_YEAR,
            "event_count": len(events),
            "people_count": len(self.people_by_id),
            "realms": realm_counts,
            "categories": category_counts,
            "mqtt_connected": self.mqtt.connected,
            "position_count": len(self.positions.all()),
            "telemetry_count": len(self.telemetry.all()),
        }

    def health(self) -> dict[str, object]:
        return {
            "status": "ok",
            "mqtt": self.mqtt.connected,
            "events": len(self.events.all()),
            "positions": len(self.positions.all()),
            "telemetry": len(self.telemetry.all()),
            "now": datetime.now(timezone.utc).isoformat(),
        }

    async def start(self) -> list[asyncio.Task[None]]:
        self.mqtt.start(asyncio.get_running_loop())
        return [
            asyncio.create_task(self.simulation.run_positions()),
            asyncio.create_task(self.simulation.run_telemetry()),
        ]

    async def stop(self, tasks: list[asyncio.Task[None]]) -> None:
        for task in tasks:
            task.cancel()
        for task in tasks:
            try:
                await task
            except asyncio.CancelledError:
                pass
        self.mqtt.stop()
