"""Anthropic Claude API provider."""

from __future__ import annotations

import os
from typing import Any

from .base import BaseProvider


class ClaudeProvider(BaseProvider):
    """Provider for Anthropic Claude models via native API.

    Supports Claude Opus 4, Sonnet 4, and Haiku 4 with full thinking
    and prompt caching capabilities.
    """

    base_url: str = "https://api.anthropic.com/v1"
    api_key_env: str = "ANTHROPIC_API_KEY"

    def __init__(self, model: str = "claude-sonnet-4-20250514", api_key: str | None = None, **kwargs: Any) -> None:
        super().__init__(model, api_key, **kwargs)
        self._api_key = api_key or os.getenv(self.api_key_env, "")
        self._client = None

    def _get_client(self):
        if self._client is None:
            from anthropic import AsyncAnthropic
            self._client = AsyncAnthropic(api_key=self._api_key)
        return self._client

    async def complete(self, prompt: str, system: str | None = None, **kwargs: Any) -> str:
        client = self._get_client()
        max_tokens = kwargs.get("max_tokens", 4096)

        # Enable thinking for Opus (best reasoning quality)
        extra = {}
        if "opus" in self.model.lower():
            extra["thinking"] = {"type": "enabled", "budget_tokens": 2000}

        response = await client.messages.create(
            model=self.model,
            system=system or "You are a helpful AI assistant.",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            **extra,
        )

        # Concatenate text blocks
        parts = []
        for block in response.content:
            if hasattr(block, "text"):
                parts.append(block.text)
        return "\n".join(parts)

    def estimate_tokens(self, prompt: str, response: str) -> int:
        # Claude's tokenizer: ~3.5 chars per token for English
        prompt_tokens = len(prompt) // 3
        response_tokens = len(response) // 3
        return prompt_tokens + response_tokens
