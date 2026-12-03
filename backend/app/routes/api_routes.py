from __future__ import annotations

from fastapi import APIRouter, Path, Query

from ..controllers.api_controller import ApiController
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


def create_api_router(controller: ApiController) -> APIRouter:
    router = APIRouter()
    router.add_api_route("/health", controller.health, methods=["GET"])
    router.add_api_route("/api/people", controller.people, methods=["GET"], response_model=list[Person])
    router.add_api_route("/api/positions", controller.positions, methods=["GET"], response_model=list[PersonPosition])
    router.add_api_route("/api/telemetry", controller.telemetry, methods=["GET"], response_model=list[PersonTelemetry])

    async def timeline(
        from_year: int = Query(MIN_YEAR, ge=MIN_YEAR, le=MAX_YEAR),
        to_year: int = Query(MAX_YEAR, ge=MIN_YEAR, le=MAX_YEAR),
        person_id: str | None = None,
        realm: str | None = None,
        q: str | None = None,
    ) -> list[TimelineEvent]:
        return await controller.timeline(from_year, to_year, person_id, realm, q)

    router.add_api_route("/api/timeline", timeline, methods=["GET"], response_model=list[TimelineEvent])
    router.add_api_route("/api/stats", controller.stats, methods=["GET"])
    router.add_api_route("/api/events", controller.create_event, methods=["POST"], response_model=TimelineEvent, status_code=201)
    router.add_api_route("/api/positions", controller.update_position, methods=["POST"], response_model=PersonPosition, status_code=201)
    router.add_api_route("/api/chat", controller.chat, methods=["POST"], response_model=ChatResponse)
    async def generate_year_event(
        year: int = Path(..., ge=MIN_YEAR, le=MAX_YEAR),
    ) -> TimelineEvent:
        return await controller.generate_year_event(year)

    router.add_api_route(
        "/api/events/year/{year}",
        generate_year_event,
        methods=["POST"],
        response_model=TimelineEvent,
    )
    router.add_api_route("/api/events/scrape", controller.scrape_events, methods=["POST"], response_model=ScrapeResult)
    return router
