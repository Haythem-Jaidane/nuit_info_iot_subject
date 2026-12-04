from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

MIN_YEAR = 2006
MAX_YEAR = 2046
Realm = Literal["Earth", "Orbit", "Moon", "Mars", "Deep space"]


class Location(BaseModel):
    label: str
    realm: Realm
    body: str
    coordinates: str
    map_x: float = Field(ge=0, le=100)
    map_y: float = Field(ge=0, le=100)


class Person(BaseModel):
    id: str
    name: str
    call_sign: str
    role: str
    origin: str
    accent: str
    status: str
    bio: str


class PersonCreate(BaseModel):
    id: str | None = Field(default=None, min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=160)
    call_sign: str = Field(min_length=1, max_length=80)
    role: str = Field(min_length=1, max_length=160)
    origin: str = Field(min_length=1, max_length=160)
    accent: str = Field(default="#75a7ff", min_length=1, max_length=32)
    status: str = Field(default="Active", min_length=1, max_length=80)
    bio: str = Field(default="", max_length=4000)


class PersonUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    call_sign: str | None = Field(default=None, min_length=1, max_length=80)
    role: str | None = Field(default=None, min_length=1, max_length=160)
    origin: str | None = Field(default=None, min_length=1, max_length=160)
    accent: str | None = Field(default=None, min_length=1, max_length=32)
    status: str | None = Field(default=None, min_length=1, max_length=80)
    bio: str | None = Field(default=None, max_length=4000)


SessionStatus = Literal["active", "paused", "completed"]


class TwinSessionCreate(BaseModel):
    person_id: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=4000)


class TwinSessionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=4000)
    status: SessionStatus | None = None


class TwinSessionRead(BaseModel):
    id: str
    person_id: str
    title: str
    description: str
    status: SessionStatus
    started_at: datetime
    updated_at: datetime
    ended_at: datetime | None


class ChatSessionCreate(BaseModel):
    person_id: str | None = Field(default=None, min_length=1, max_length=100)
    title: str | None = Field(default=None, min_length=1, max_length=200)


class ChatSessionUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class ChatMessageCreate(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    year: int | None = Field(default=None, ge=MIN_YEAR, le=MAX_YEAR)
    month: int | None = Field(default=None, ge=1, le=12)


class ChatMessageRead(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class ChatSessionRead(BaseModel):
    id: str
    person_id: str | None
    title: str
    created_at: datetime
    updated_at: datetime
    messages: list[ChatMessageRead] = Field(default_factory=list)


class PositionPoint(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    recorded_at: str


class PersonPosition(BaseModel):
    person_id: str
    person_name: str
    call_sign: str
    realm: Realm
    body: str
    label: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    status: str
    heading: float = Field(ge=0, le=360)
    speed_kmh: float = Field(ge=0)
    updated_at: str
    trail: list[PositionPoint] = Field(default_factory=list)


class PositionUpdate(BaseModel):
    person_id: str
    realm: Realm
    body: str
    label: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    status: str = "moving"
    heading: float = Field(default=0, ge=0, le=360)
    speed_kmh: float = Field(default=0, ge=0)


class PersonTelemetry(BaseModel):
    person_id: str
    person_name: str
    call_sign: str
    heartbeat_bpm: int = Field(ge=30, le=220)
    brain_status: str
    brain_load: int = Field(ge=0, le=100)
    oxygen_pct: float = Field(ge=0, le=100)
    signal_quality: int = Field(ge=0, le=100)
    egg_trace: list[float] = Field(default_factory=list)
    updated_at: str


class TimelineEvent(BaseModel):
    id: str
    year: int = Field(ge=MIN_YEAR, le=MAX_YEAR)
    date: str
    person_id: str
    person_name: str
    title: str
    achievement: str
    summary: str
    impact: str
    location: Location
    category: str
    tags: list[str]
    source: str = "fictional-ledger"
    created_at: str


class EventCreate(BaseModel):
    year: int = Field(ge=MIN_YEAR, le=MAX_YEAR)
    person_id: str
    title: str
    achievement: str
    summary: str
    impact: str
    location: Location
    category: str = "Collective progress"
    tags: list[str] = Field(default_factory=list)


class ChatHistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[ChatHistoryMessage] = Field(default_factory=list, max_length=12)
    person_id: str | None = None
    simulation_session_id: str | None = Field(default=None, min_length=1, max_length=100)
    simulation_person_ids: list[str] = Field(default_factory=list, max_length=100)
    year: int | None = Field(default=None, ge=MIN_YEAR, le=MAX_YEAR)
    month: int | None = Field(default=None, ge=1, le=12)


class ChatResponse(BaseModel):
    answer: str
    model: str
    sources: list[str] = Field(default_factory=list)


class ScrapeResult(BaseModel):
    feeds_configured: int
    feeds_scanned: int
    events_added: int
    duplicates: int
    entries_skipped: int
    errors: list[str] = Field(default_factory=list)
