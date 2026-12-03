from __future__ import annotations

import asyncio
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app.seed_data import EVENTS, PEOPLE_BY_ID
from app.services.event_knowledge_service import EventKnowledgeService
from app.services.event_service import EventService
from app.services.year_event_generation_service import YearEventGenerationService


async def run_inline(function, *args, **kwargs):
    return function(*args, **kwargs)


class YearEventGenerationTests(unittest.IsolatedAsyncioTestCase):
    async def test_historical_year_uses_events_md_and_publishes_one_idempotent_event(self) -> None:
        published = []
        broadcasted = []

        async def broadcast(event) -> None:
            broadcasted.append(event.id)

        events = EventService(EVENTS, PEOPLE_BY_ID, published.append, broadcast)
        knowledge = EventKnowledgeService()
        completion_calls: list[tuple[list[dict[str, str]], float]] = []

        def complete(messages, temperature):
            completion_calls.append((messages, temperature))
            request = json.loads(messages[1]["content"])
            record = request["reference_records_from_events_md"][0]
            content = json.dumps(
                {
                    "record_id": record["record_id"],
                    "title": "New Horizons begins its journey to Pluto",
                    "achievement": "New Horizons launches toward Pluto",
                    "summary": "NASA launched New Horizons toward Pluto.",
                    "impact": "The mission opened a new frontier for robotic exploration.",
                    "date": "2006-01-19",
                    "location": {"label": "Cape Canaveral, Florida, Earth", "realm": "Earth"},
                    "category": "Space exploration",
                    "tags": ["Pluto"],
                }
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

        service = YearEventGenerationService(events, knowledge, complete)
        with patch("app.services.year_event_generation_service.asyncio.to_thread", run_inline):
            generated = await service.generate(2006)
            repeated = await service.generate(2006)

        self.assertEqual(generated.id, "evt-year-featured-2006")
        self.assertEqual(generated.date, "2006-01-19")
        self.assertEqual(generated.source, "https://www.nasa.gov/history/15-years-ago-new-horizons-launched-to-pluto-and-beyond/")
        self.assertIn("historical", generated.tags)
        self.assertIs(repeated, generated)
        self.assertEqual(len(completion_calls), 1)
        self.assertEqual(completion_calls[0][1], 0.2)
        self.assertEqual(published, [generated])
        self.assertEqual(broadcasted, [generated.id])

    async def test_unverified_year_is_generated_as_explicit_fiction(self) -> None:
        events = EventService(EVENTS, PEOPLE_BY_ID, lambda _event: None, lambda _event: asyncio.sleep(0))
        captured: dict[str, object] = {}

        def complete(messages, temperature):
            captured["messages"] = messages
            captured["temperature"] = temperature
            content = json.dumps(
                {
                    "record_id": None,
                    "title": "A shared ocean observatory opens",
                    "achievement": "Humanity opens a shared ocean observatory network",
                    "summary": "Research stations share ocean observations in real time.",
                    "impact": "The fictional network helps coordinate climate research.",
                    "date": "2046-05-14",
                    "location": {
                        "label": "Global ocean research network",
                        "realm": "Earth",
                        "body": "Earth",
                        "coordinates": "Fictional network",
                    },
                    "category": "Shared science",
                    "tags": ["oceans"],
                }
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

        with patch("app.services.year_event_generation_service.asyncio.to_thread", run_inline):
            generated = await YearEventGenerationService(events, EventKnowledgeService(), complete).generate(2046)

        self.assertEqual(generated.year, 2046)
        self.assertEqual(generated.date, "2046-05-14")
        self.assertEqual(generated.source, "ai-fictional-ledger")
        self.assertEqual(generated.category, "Fictional future milestone")
        self.assertTrue({"ai-generated", "fictional", "speculative"}.issubset(generated.tags))
        self.assertEqual(captured["temperature"], 0.85)
        self.assertIn("must be unmistakably fictional", captured["messages"][0]["content"])

    async def test_year_range_is_validated(self) -> None:
        service = YearEventGenerationService(
            EventService(EVENTS, PEOPLE_BY_ID, lambda _event: None, lambda _event: asyncio.sleep(0)),
            EventKnowledgeService(),
            lambda _messages, _temperature: None,
        )
        with self.assertRaises(ValueError):
            await service.generate(2047)


class EventKnowledgeTests(unittest.TestCase):
    def test_retrieves_verified_and_speculative_year_records_with_clear_status(self) -> None:
        knowledge = EventKnowledgeService(Path(__file__).parents[1] / "app" / "data" / "events.md")

        historical = knowledge.retrieve("human achievement", year_scope=(2006, 2006))
        future = knowledge.retrieve("human achievement", year_scope=(2046, 2046))

        self.assertTrue(historical.records)
        self.assertTrue(all(record.is_historical for record in historical.records))
        self.assertFalse(historical.creative_allowed)
        self.assertTrue(future.records)
        self.assertFalse(any(record.is_historical for record in future.records))
        self.assertTrue(future.creative_allowed)
        self.assertEqual(future.records[0].to_context()["record_type"], "original_speculative_timeline")


if __name__ == "__main__":
    unittest.main()
