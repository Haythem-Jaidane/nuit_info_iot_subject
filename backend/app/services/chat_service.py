from __future__ import annotations

import asyncio
from typing import Any

from ..agents.chat_agent import ChatAgent, ChatNotConfiguredError
from ..chains.chat_chain import ChatChain
from ..models import ChatRequest, ChatResponse, Person
from .event_knowledge_service import EventKnowledgeService
from .event_service import EventService
from .position_service import PositionService
from .telemetry_service import TelemetryService


class ChatService:
    """Application-facing chat API delegating provider and chain work."""

    def __init__(
        self,
        events: EventService,
        people: dict[str, Person] | None = None,
        positions: PositionService | None = None,
        telemetry: TelemetryService | None = None,
        event_knowledge: EventKnowledgeService | None = None,
    ) -> None:
        self.events = events
        self.people = people or {}
        self.positions = positions
        self.telemetry = telemetry
        self.event_knowledge = event_knowledge or EventKnowledgeService()
        self.agent = ChatAgent()
        self.chain = ChatChain(
            events=events,
            agent=self.agent,
            people=self.people,
            positions=positions,
            telemetry=telemetry,
            event_knowledge=self.event_knowledge,
        )

    @property
    def model_name(self) -> str:
        return self.agent.model_name

    async def ask(self, request: ChatRequest) -> ChatResponse:
        if not self.model_name:
            raise ChatNotConfiguredError("Set LITELLM_MODEL in backend/.env to enable chat.")
        return await asyncio.to_thread(self.chain.invoke, request)

    def complete(self, messages: list[dict[str, str]], temperature: float = 0.2) -> Any:
        """Call the configured provider; shared with event generation."""
        return self.agent.complete(messages, temperature)
