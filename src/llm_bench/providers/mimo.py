"""Xiaomi MiMo API provider (OpenAI-compatible)."""

from __future__ import annotations

import os
from typing import Any

from .openai import OpenAIProvider


class MiMoProvider(OpenAIProvider):
    """Provider for Xiaomi MiMo models via OpenAI-compatible API.

    MiMo base URL: https://token-plan-sgp.xiaomimimo.com/v1
    Models: mimo-v2.5-pro, mimo-v2.5-flash
    """

    base_url: str = "https://token-plan-sgp.xiaomimimo.com/v1"
    api_key_env: str = "MIMO_API_KEY"

    def __init__(
        self,
        model: str = "mimo-v2.5-pro",
        api_key: str | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            model=model,
            api_key=api_key or os.getenv(self.api_key_env, ""),
            base_url=os.getenv("MIMO_BASE_URL", self.base_url),
            **kwargs,
        )

    def estimate_tokens(self, prompt: str, response: str) -> int:
        # MiMo uses a different tokenization ratio (~2.8 chars/token for Chinese)
        prompt_tokens = len(prompt) // 3
        response_tokens = len(response) // 3
        # Apply 0.8x non-peak discount factor if applicable
        return int((prompt_tokens + response_tokens) * self._peak_discount())

    @staticmethod
    def _peak_discount() -> float:
        from datetime import datetime, timezone

        hour = datetime.now(timezone.utc).hour
        return 0.8 if 16 <= hour < 24 else 1.0
