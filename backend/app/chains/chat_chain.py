from __future__ import annotations

import json
import re
import secrets
import threading
from collections import OrderedDict
from typing import Any

from ..agents.chat_agent import ChatAgent
from ..models import ChatRequest, ChatResponse, Person, TimelineEvent
from ..prompts.chat_prompts import build_chat_messages
from ..services.event_knowledge_service import EventKnowledgeResult, EventKnowledgeService
from ..services.event_service import EventService
from ..services.position_service import PositionService
from ..services.telemetry_service import TelemetryService


class ChatChain:
    """Builds context, applies the prompt, and returns a chat response."""

    def __init__(
        self,
        events: EventService,
        agent: ChatAgent,
        people: dict[str, Person] | None = None,
        positions: PositionService | None = None,
        telemetry: TelemetryService | None = None,
        event_knowledge: EventKnowledgeService | None = None,
    ) -> None:
        self.events = events
        self.agent = agent
        self.people = people or {}
        self.positions = positions
        self.telemetry = telemetry
        self.event_knowledge = event_knowledge or EventKnowledgeService()
        self._impostor_by_session: OrderedDict[str, str] = OrderedDict()
        self._impostor_lock = threading.Lock()

    def invoke(self, request: ChatRequest) -> ChatResponse:
        person = self._get_person(request.person_id)
        context_events = self._find_relevant_events(
            request.message,
            person_id=request.person_id,
            year=request.year,
            month=request.month,
        )
        context = "\n".join(self._serialize_event(event) for event in context_events)
        knowledge = self.event_knowledge.retrieve(
            request.message,
            year_scope=self._year_scope(request),
        )
        knowledge_context = "\n".join(
            json.dumps(record.to_context(), ensure_ascii=False)
            for record in knowledge.records
        )
        is_impostor = self._is_impostor_for_request(request, person)
        messages = build_chat_messages(
            request,
            person=person,
            subject_context=self._build_subject_context(person) if person is not None else "",
            knowledge_context=knowledge_context,
            context=context,
            year_policy=self._year_policy(knowledge),
            is_impostor=is_impostor,
        )
        response = self.agent.complete(
            messages,
            temperature=0.75 if knowledge.creative_allowed else 0.2,
        )
        sources = list(dict.fromkeys(
            [
                event.source
                for event in context_events
                if event.source.startswith(("https://", "http://"))
            ]
            + [source for record in knowledge.records for source in record.sources]
        ))
        return ChatResponse(
            answer=self.agent.content_to_text(response.choices[0].message.content),
            model=getattr(response, "model", None) or self.agent.model_name,
            sources=sources,
        )

    def _is_impostor_for_request(self, request: ChatRequest, person: Person | None) -> bool:
        session_id = request.simulation_session_id
        if person is None or session_id is None:
            return False

        participant_ids = tuple(dict.fromkeys(
            person_id
            for person_id in request.simulation_person_ids
            if person_id in self.people
        ))
        if not participant_ids or person.id not in participant_ids:
            return False

        with self._impostor_lock:
            impostor_id = self._impostor_by_session.get(session_id)
            if impostor_id is None:
                impostor_id = secrets.choice(participant_ids)
                self._impostor_by_session[session_id] = impostor_id
                if len(self._impostor_by_session) > 512:
                    self._impostor_by_session.popitem(last=False)
            else:
                self._impostor_by_session.move_to_end(session_id)
        return person.id == impostor_id

    def _get_person(self, person_id: str | None) -> Person | None:
        if person_id is None:
            return None
        person = self.people.get(person_id)
        if person is None:
            raise KeyError(person_id)
        return person

    def _build_subject_context(self, person: Person) -> str:
        payload: dict[str, Any] = {
            "id": person.id,
            "name": person.name,
            "call_sign": person.call_sign,
            "role": person.role,
            "origin": person.origin,
            "status": person.status,
            "bio": person.bio,
        }
        position = self.positions.store.get(person.id) if self.positions is not None else None
        if position is not None:
            payload["current_position"] = {
                "realm": position.realm,
                "body": position.body,
                "label": position.label,
                "status": position.status,
                "latitude": position.latitude,
                "longitude": position.longitude,
                "speed_kmh": position.speed_kmh,
                "updated_at": position.updated_at,
            }
        vitals = self.telemetry.store.get(person.id) if self.telemetry is not None else None
        if vitals is not None:
            payload["current_telemetry"] = {
                "heartbeat_bpm": vitals.heartbeat_bpm,
                "brain_status": vitals.brain_status,
                "brain_load": vitals.brain_load,
                "oxygen_pct": vitals.oxygen_pct,
                "signal_quality": vitals.signal_quality,
                "updated_at": vitals.updated_at,
            }
        return json.dumps(payload, ensure_ascii=False)

    @staticmethod
    def _year_scope(request: ChatRequest) -> tuple[int, int] | None:
        range_match = re.search(
            r"\b(20\d{2})\s*(?:-|–|—|to|through)\s*(20\d{2})\b",
            request.message,
            flags=re.IGNORECASE,
        )
        if range_match:
            start, end = int(range_match.group(1)), int(range_match.group(2))
            if 2006 <= start <= 2046 and 2006 <= end <= 2046:
                return (start, end)
        years = [int(value) for value in re.findall(r"\b20\d{2}\b", request.message)]
        if years:
            valid_years = [year for year in years if 2006 <= year <= 2046]
            if valid_years:
                return (valid_years[0], valid_years[0])
        if request.year is not None:
            return (request.year, request.year)
        return None

    @staticmethod
    def _year_policy(knowledge: EventKnowledgeResult) -> str:
        if knowledge.year_scope is None:
            return "No explicit target year; do not invent historical facts."
        start, end = knowledge.year_scope
        historical = sorted(year for year in knowledge.historical_years if start <= year <= end)
        missing = [year for year in range(start, end + 1) if year not in knowledge.historical_years]
        if start == end and start in knowledge.historical_years:
            return f"{start} has verified historical records; answer from those records and do not invent."
        if start == end:
            return f"No verified historical record exists for {start}; creative content is allowed only if clearly labelled fictional and AI-generated."
        if missing:
            return (
                f"The range includes verified years {historical[:12]} and years without verified history "
                f"{missing[:12]}; keep historical years factual and label any creative entries for other years fictional."
            )
        return f"Years {start}–{end} have verified historical records; answer from those records and do not invent."

    def _find_relevant_events(
        self,
        query: str,
        limit: int = 8,
        person_id: str | None = None,
        year: int | None = None,
        month: int | None = None,
    ) -> list[TimelineEvent]:
        events = self.events.all()
        if person_id is not None:
            events = [event for event in events if event.person_id == person_id]
        terms = set(re.findall(r"[\w'-]{3,}", query.casefold()))
        cutoff = f"{year:04d}-{month or 12:02d}-31" if year is not None else None
        scored: list[tuple[int, int, int, TimelineEvent]] = []
        for event in events:
            searchable = " ".join(
                [event.person_name, event.title, event.achievement, event.summary, event.impact, *event.tags]
            ).casefold()
            score = sum(term in searchable for term in terms)
            if score:
                not_future = 1 if (cutoff is None or event.date <= cutoff) else 0
                scored.append((score, not_future, event.year, event))
        if not scored:
            if cutoff is not None:
                occurred = [event for event in events if event.date <= cutoff]
                if occurred:
                    return occurred[-limit:]
            return events[-limit:]
        scored.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
        return [event for _, _, _, event in scored[:limit]]

    @staticmethod
    def _serialize_event(event: TimelineEvent) -> str:
        return json.dumps(
            {
                "year": event.year,
                "date": event.date,
                "person": event.person_name,
                "title": event.title,
                "achievement": event.achievement,
                "summary": event.summary,
                "impact": event.impact,
                "location": event.location.label,
                "category": event.category,
                "source": event.source,
            },
            ensure_ascii=False,
        )
