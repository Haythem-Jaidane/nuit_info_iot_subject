from __future__ import annotations

import asyncio
import os
import sys
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from app.models import ChatRequest
from app.seed_data import EVENTS, PEOPLE_BY_ID
from app.services.chat_service import ChatService
from app.services.event_service import EventService


class FakeRouter:
    options: dict[str, object] = {}
    request: dict[str, object] = {}

    def __init__(self, **options: object) -> None:
        type(self).options = options

    def completion(self, **request: object) -> SimpleNamespace:
        type(self).request = request
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content="A fictional timeline answer.")
                )
            ],
            model="anthropic/claude-haiku-latest",
        )


def fake_litellm_module() -> ModuleType:
    module = ModuleType("litellm")
    module.Router = FakeRouter  # type: ignore[attr-defined]
    module.drop_params = False  # type: ignore[attr-defined]
    return module


async def run_inline(function, *args, **kwargs):
    return function(*args, **kwargs)


class ChatServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_routes_seed_context_through_litellm_with_provider_fallback(self) -> None:
        with (
            patch.dict(
                os.environ,
                {
                    "LITELLM_MODEL": "openai/gpt-mini-latest",
                    "LITELLM_FALLBACK_MODELS": "anthropic/claude-haiku-latest",
                },
            ),
            patch.dict(sys.modules, {"litellm": fake_litellm_module()}),
            patch("app.services.chat_service.asyncio.to_thread", run_inline),
        ):
            events = EventService(
                EVENTS,
                PEOPLE_BY_ID,
                lambda _event: None,
                lambda _event: asyncio.sleep(0),
            )
            service = ChatService(events)
            response = await service.ask(
                ChatRequest(message="What did the climate commons do in 2006?")
            )

        self.assertEqual(
            FakeRouter.options["fallbacks"],
            [{"universe-chat-primary": ["universe-chat-fallback-1"]}],
        )
        self.assertEqual(
            [item["litellm_params"]["model"] for item in FakeRouter.options["model_list"]],
            ["openai/gpt-mini-latest", "anthropic/claude-haiku-latest"],
        )
        self.assertEqual(FakeRouter.request["model"], "universe-chat-primary")
        messages = FakeRouter.request["messages"]
        system_message = next(message for message in messages if message["role"] == "system")
        self.assertIn("The first open climate commons", system_message["content"])
        self.assertIn("fictional", system_message["content"])
        self.assertIn("New Horizons launches toward Pluto", system_message["content"])
        self.assertEqual(response.answer, "A fictional timeline answer.")
        self.assertEqual(response.model, "anthropic/claude-haiku-latest")
        self.assertIn(
            "https://www.nasa.gov/history/15-years-ago-new-horizons-launched-to-pluto-and-beyond/",
            response.sources,
        )
        self.assertEqual(FakeRouter.request["temperature"], 0.2)

    async def test_chat_enables_clearly_labeled_creativity_for_unverified_year(self) -> None:
        with (
            patch.dict(os.environ, {"LITELLM_MODEL": "openai/gpt-mini-latest"}),
            patch.dict(sys.modules, {"litellm": fake_litellm_module()}),
            patch("app.services.chat_service.asyncio.to_thread", run_inline),
        ):
            events = EventService(
                EVENTS,
                PEOPLE_BY_ID,
                lambda _event: None,
                lambda _event: asyncio.sleep(0),
            )
            service = ChatService(events)
            await service.ask(ChatRequest(message="Tell me the event of 2046", year=2046))

        messages = FakeRouter.request["messages"]
        system_message = next(message for message in messages if message["role"] == "system")
        self.assertIn("clearly labelled fictional and AI-generated", system_message["content"])
        self.assertIn("original_speculative_timeline", system_message["content"])
        self.assertEqual(FakeRouter.request["temperature"], 0.75)


if __name__ == "__main__":
    unittest.main()
