"""Base benchmark class — all benchmark suites inherit from this."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class BaseBenchmark(ABC):
    """Abstract base for benchmark test suites.

    Each benchmark category (code gen, reasoning, tool use) provides
    a concrete implementation with its own test cases and scoring logic.
    """

    name: str = ""
    description: str = ""
    case_count: int = 0

    @abstractmethod
    def load_cases(self) -> list[dict[str, Any]]:
        """Load benchmark test cases.

        Returns:
            List of test case dicts with keys:
            - 'id': unique case identifier
            - 'prompt': the input prompt
            - 'expected': expected output (for scoring)
            - 'type': 'code' | 'reasoning' | 'tool_use'
            - 'requirements': list of required elements
            - 'baseline_tokens': expected token count for baseline
            - 'difficulty': 'easy' | 'medium' | 'hard'
        """

    @abstractmethod
    def get_case(self, case_id: str) -> dict[str, Any] | None:
        """Retrieve a specific test case by ID."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(cases={self.case_count})"
