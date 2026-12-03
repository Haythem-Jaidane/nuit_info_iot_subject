from __future__ import annotations

import logging

from fastapi import HTTPException

logger = logging.getLogger(__name__)

from ..models import (
    ChatRequest,
    ChatResponse,
    EventCreate,
    MAX_YEAR,
    MIN_YEAR,
    Person,
    PersonPosition,
    PersonTelemetry,
    PositionUpdate,
    ScrapeResult,
    TimelineEvent,
)
from ..services.chat_service import ChatNotConfiguredError
from ..services.event_scraping_service import NoEventFeedsConfigured
from ..services.runtime import TwinRuntime


class ApiController:
    def __init__(self, runtime: TwinRuntime) -> None:
        self.runtime = runtime

    async def health(self) -> dict[str, object]:
        return self.runtime.health()

    async def people(self) -> list[Person]:
        return self.runtime.people()

    async def positions(self) -> list[PersonPosition]:
        return self.runtime.positions.all()

    async def telemetry(self) -> list[PersonTelemetry]:
        return self.runtime.telemetry.all()

    async def timeline(
        self,
        from_year: int = MIN_YEAR,
        to_year: int = MAX_YEAR,
        person_id: str | None = None,
        realm: str | None = None,
        q: str | None = None,
    ) -> list[TimelineEvent]:
        return self.runtime.events.filter(min(from_year, to_year), max(from_year, to_year), person_id, realm, q)

    async def stats(self) -> dict[str, object]:
        return self.runtime.stats()

    async def create_event(self, payload: EventCreate) -> TimelineEvent:
        try:
            return await self.runtime.events.create(payload)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown person: {exc.args[0]}") from exc

    async def update_position(self, payload: PositionUpdate) -> PersonPosition:
        try:
            return await self.runtime.positions.update(payload)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown person: {exc.args[0]}") from exc

    async def chat(self, payload: ChatRequest) -> ChatResponse:
        try:
            return await self.runtime.chat.ask(payload)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown person: {exc.args[0]}") from exc
        except ChatNotConfiguredError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Chat completion failed")
            status_code = getattr(exc, "status_code", None)
            if status_code == 503 or "ServiceUnavailableError" in type(exc).__name__ or "UNAVAILABLE" in str(exc):
                raise HTTPException(
                    status_code=503,
                    detail="Gemini is temporarily experiencing high demand (503). Please try again shortly.",
                ) from exc
            raise HTTPException(status_code=502, detail="The configured LiteLLM provider could not answer.") from exc

    async def generate_year_event(self, year: int) -> TimelineEvent:
        try:
            return await self.runtime.year_event_generation.generate(year)
        except ChatNotConfiguredError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Year event generation failed")
            status_code = getattr(exc, "status_code", None)
            if status_code == 503 or "ServiceUnavailableError" in type(exc).__name__ or "UNAVAILABLE" in str(exc):
                raise HTTPException(
                    status_code=503,
                    detail="The configured LiteLLM provider is temporarily unavailable; retry shortly.",
                ) from exc
            raise HTTPException(status_code=502, detail="The configured LiteLLM provider could not generate a year event.") from exc

    async def scrape_events(self) -> ScrapeResult:
        try:
            return await self.runtime.scraper.scrape()
        except NoEventFeedsConfigured as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
