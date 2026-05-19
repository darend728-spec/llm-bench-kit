"""Base provider interface for model API adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseProvider(ABC):
    """Abstract base for model API providers.

    All provider implementations must implement `complete` for text generation
    and `estimate_tokens` for cost tracking.
    """

    base_url: str = ""
    api_key_env: str = ""

    def __init__(self, model: str, api_key: str | None = None, **kwargs: Any) -> None:
        self.model = model
        self.api_key = api_key
        self.options = kwargs

    @abstractmethod
    async def complete(self, prompt: str, system: str | None = None, **kwargs: Any) -> str:
        """Send a prompt and return the model's response text."""

    @abstractmethod
    def estimate_tokens(self, prompt: str, response: str) -> int:
        """Estimate total tokens used (prompt + response)."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(model={self.model})"
