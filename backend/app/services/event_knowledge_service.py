from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_HEADING = re.compile(r"^###\s+(?P<year>\d{4})\s+\|\s+(?P<title>.+?)\s*$")
_FIELD = re.compile(r"^(?P<key>[a-z][a-z0-9_-]*):\s*(?P<value>.*)$")
_TOKEN = re.compile(r"[\w'-]{3,}", re.UNICODE)


@dataclass(frozen=True)
class EventKnowledgeRecord:
    year: int
    heading: str
    fields: dict[str, str]
    sources: tuple[str, ...]

    @property
    def is_historical(self) -> bool:
        return self.fields.get("record_type", "").startswith("verified_historical") or (
            self.fields.get("record_type", "").startswith("verified_")
            and "speculative" not in self.fields.get("record_type", "")
        )

    def search_text(self) -> str:
        return " ".join(
            [
                self.heading,
                str(self.year),
                self.fields.get("title", ""),
                self.fields.get("summary", ""),
                self.fields.get("significance", ""),
                self.fields.get("domain", ""),
                self.fields.get("entities", ""),
                self.fields.get("keywords", ""),
                self.fields.get("original_text", ""),
            ]
        ).casefold()

    def to_context(self) -> dict[str, Any]:
        return {
            "record_id": self.fields.get("record_id", ""),
            "year": self.year,
            "title": self.fields.get("title", self.heading),
            "record_type": self.fields.get("record_type", "unknown"),
            "status": self.fields.get("status", "verified" if self.is_historical else "unknown"),
            "date": self.fields.get("event_date", str(self.year)),
            "location": self.fields.get("location", ""),
            "summary": self.fields.get("summary", ""),
            "significance": self.fields.get("significance", ""),
            "entities": self.fields.get("entities", ""),
            "keywords": self.fields.get("keywords", ""),
            "original_text": self.fields.get("original_text", ""),
            "sources": list(self.sources),
        }


@dataclass(frozen=True)
class EventKnowledgeResult:
    records: tuple[EventKnowledgeRecord, ...]
    year_scope: tuple[int, int] | None
    historical_years: frozenset[int]

    @property
    def creative_allowed(self) -> bool:
        if self.year_scope is None:
            return False
        start_year, end_year = self.year_scope
        return any(year not in self.historical_years for year in range(start_year, end_year + 1))

    @property
    def has_historical_records(self) -> bool:
        return any(record.is_historical for record in self.records)


class EventKnowledgeService:
    """Loads and retrieves self-contained event records from events.md."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path(__file__).resolve().parent.parent / "data" / "events.md"
        self.records = self._parse(self.path.read_text(encoding="utf-8"))
        self._historical_years = frozenset(record.year for record in self.records if record.is_historical)

    @staticmethod
    def _parse(markdown: str) -> tuple[EventKnowledgeRecord, ...]:
        records: list[EventKnowledgeRecord] = []
        current_year: int | None = None
        current_heading = ""
        fields: dict[str, str] = {}
        sources: list[str] = []
        reading_sources = False

        def finish_record() -> None:
            if current_year is not None:
                records.append(
                    EventKnowledgeRecord(
                        year=current_year,
                        heading=current_heading,
                        fields=dict(fields),
                        sources=tuple(dict.fromkeys(sources)),
                    )
                )

        for line in markdown.splitlines():
            heading_match = _HEADING.match(line)
            if heading_match:
                finish_record()
                current_year = int(heading_match.group("year"))
                current_heading = heading_match.group("title")
                fields = {}
                sources = []
                reading_sources = False
                continue

            if current_year is None:
                continue

            if reading_sources and line.startswith("  - "):
                source = line[4:].strip()
                if source.startswith(("https://", "http://")):
                    sources.append(source)
                continue

            if not line.strip():
                reading_sources = False
                continue

            field_match = _FIELD.match(line)
            if not field_match:
                reading_sources = False
                continue

            key = field_match.group("key")
            value = field_match.group("value").strip()
            if key == "sources":
                reading_sources = True
                if value.startswith(("https://", "http://")):
                    sources.append(value)
                continue

            reading_sources = False
            if value.startswith('"') and value.endswith('"'):
                try:
                    value = json.loads(value)
                except json.JSONDecodeError:
                    value = value[1:-1]
            fields[key] = value

        finish_record()
        return tuple(records)

    @staticmethod
    def _score(query_terms: set[str], record: EventKnowledgeRecord) -> int:
        if not query_terms:
            return 0
        fields = record.fields
        title = " ".join((record.heading, fields.get("title", ""))).casefold()
        body = " ".join(
            fields.get(key, "")
            for key in ("summary", "significance", "domain", "entities", "keywords", "original_text")
        ).casefold()
        title_tokens = set(_TOKEN.findall(title))
        body_tokens = set(_TOKEN.findall(body))
        return sum(3 if term in title_tokens else 1 if term in body_tokens else 0 for term in query_terms)

    def retrieve(
        self,
        query: str,
        year_scope: tuple[int, int] | None = None,
        limit: int = 12,
    ) -> EventKnowledgeResult:
        query_terms = set(_TOKEN.findall(query.casefold()))
        if year_scope is None:
            candidates = [
                record
                for record in self.records
                if self._score(query_terms, record) > 0
            ]
        else:
            start_year, end_year = sorted(year_scope)
            year_scope = (start_year, end_year)
            candidates = [
                record for record in self.records if start_year <= record.year <= end_year
            ]

        if year_scope is not None and year_scope[0] == year_scope[1]:
            candidates.sort(
                key=lambda record: (
                    not record.is_historical,
                    -self._score(query_terms, record),
                    record.heading.casefold(),
                )
            )
        else:
            candidates.sort(
                key=lambda record: (
                    -self._score(query_terms, record),
                    not record.is_historical,
                    record.year,
                )
            )

        return EventKnowledgeResult(
            records=tuple(candidates[: max(0, limit)]),
            year_scope=year_scope,
            historical_years=self._historical_years,
        )
