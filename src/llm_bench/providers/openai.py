"""OpenAI API provider (also serves as OpenAI-compatible base)."""

from __future__ import annotations

import os
from typing import Any

from .base import BaseProvider


class OpenAIProvider(BaseProvider):
    """Provider for OpenAI models via native API.

    Also serves as the base for OpenAI-compatible providers (MiMo, DeepSeek, etc.)
    by allowing base_url override.
    """

    base_url: str = "https://api.openai.com/v1"
    api_key_env: str = "OPENAI_API_KEY"

    def __init__(
        self,
        model: str = "gpt-4o",
        api_key: str | None = None,
        base_url: str | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(model, api_key, **kwargs)
        self._api_key = api_key or os.getenv(self.api_key_env, "")
        self._base_url = base_url or self.base_url
        self._client = None

    def _get_client(self):
        if self._client is None:
            from openai import AsyncOpenAI
            self._client = AsyncOpenAI(
                api_key=self._api_key,
                base_url=self._base_url,
            )
        return self._client

    async def complete(self, prompt: str, system: str | None = None, **kwargs: Any) -> str:
        client = self._get_client()
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = await client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=kwargs.get("max_tokens", 4096),
            temperature=kwargs.get("temperature", 0.3),
        )

        return response.choices[0].message.content or ""

    def estimate_tokens(self, prompt: str, response: str) -> int:
        prompt_tokens = len(prompt) // 3
        response_tokens = len(response) // 3
        return prompt_tokens + response_tokens
