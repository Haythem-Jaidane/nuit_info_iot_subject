from __future__ import annotations

import json
import os
import threading
from typing import Any


class ChatNotConfiguredError(RuntimeError):
    """Raised when no LiteLLM model has been configured."""


class ChatAgent:
    """Provider-facing agent; prompt construction and retrieval live elsewhere."""

    def __init__(self) -> None:
        self.model_name = os.getenv("LITELLM_MODEL", "").strip()
        self.api_base = os.getenv("LITELLM_API_BASE", "").strip()
        self.api_key = os.getenv("LITELLM_API_KEY", "").strip()
        self.fallback_models = [
            model.strip()
            for model in os.getenv("LITELLM_FALLBACK_MODELS", "").split(",")
            if model.strip()
        ]
        try:
            self.num_retries = max(0, int(os.getenv("LITELLM_NUM_RETRIES", "2")))
        except ValueError:
            self.num_retries = 2
        self._router: Any | None = None
        self._router_lock = threading.Lock()

    def complete(self, messages: list[dict[str, str]], temperature: float = 0.2) -> Any:
        if not self.model_name:
            raise ChatNotConfiguredError("Set LITELLM_MODEL in backend/.env to enable chat.")
        return self._get_router().completion(
            model="universe-chat-primary",
            messages=messages,
            temperature=temperature,
            drop_params=True,
        )

    def _get_router(self) -> Any:
        with self._router_lock:
            if self._router is not None:
                return self._router

            import litellm
            from litellm import Router

            litellm.drop_params = True
            primary_group = "universe-chat-primary"
            primary_params: dict[str, str] = {"model": self.model_name}
            if self.api_base:
                primary_params["api_base"] = self.api_base
            if self.api_key:
                primary_params["api_key"] = self.api_key

            model_list: list[dict[str, Any]] = [
                {"model_name": primary_group, "litellm_params": primary_params}
            ]
            fallback_groups: list[str] = []
            for index, model_name in enumerate(self.fallback_models, start=1):
                group = f"universe-chat-fallback-{index}"
                model_list.append(
                    {"model_name": group, "litellm_params": {"model": model_name}}
                )
                fallback_groups.append(group)

            router_options: dict[str, Any] = {
                "model_list": model_list,
                "num_retries": self.num_retries,
                "retry_after": 1,
            }
            if fallback_groups:
                router_options["fallbacks"] = [{primary_group: fallback_groups}]
                router_options["max_fallbacks"] = len(fallback_groups)
            self._router = Router(**router_options)
            return self._router

    @staticmethod
    def content_to_text(content: Any) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return "".join(
                str(part.get("text", "")) if isinstance(part, dict) else str(part)
                for part in content
            )
        return json.dumps(content, ensure_ascii=False)
