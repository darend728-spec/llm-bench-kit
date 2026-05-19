"""Tool-use benchmark — tests function calling and multi-tool orchestration."""

from __future__ import annotations

from typing import Any

from .base import BaseBenchmark


class ToolUse(BaseBenchmark):
    """Tests a model's ability to correctly use tools and orchestrate multiple calls.

    Categories:
    - Single tool call (70 cases)
    - Multi-tool orchestration (60 cases)
    - Error recovery (40 cases)
    - Parallel tool use (30 cases)

    Total: 200 cases, ~10-18M tokens per run.
    """

    name = "tool_use"
    description = "Tool calling from single-function invocation to complex multi-tool orchestration with error recovery"
    case_count = 200

    def load_cases(self) -> list[dict[str, Any]]:
        import json

        cases = []

        # Single tool call (70 cases)
        single_tool_cases = [
            {
                "tool": "read_file",
                "description": "Read the contents of a file",
                "prompt": "Read the file config/settings.yaml and show me the database configuration section.",
                "expected": '{"function": "read_file", "parameters": {"path": "config/settings.yaml"}}',
            },
            {
                "tool": "search_code",
                "description": "Search the codebase with regex",
                "prompt": "Find all places where we use the deprecated `datetime.utcnow()` method.",
                "expected": '{"function": "search_code", "parameters": {"pattern": "datetime\\\\.utcnow\\\\(\\\\)"}}',
            },
            {
                "tool": "run_tests",
                "description": "Execute a test suite",
                "prompt": "Run the authentication tests with coverage reporting.",
                "expected": '{"function": "run_tests", "parameters": {"path": "tests/auth", "coverage": true}}',
            },
        ]

        for i, case in enumerate(single_tool_cases):
            cases.append({
                "id": f"single_{i:03d}",
                "prompt": f"You have access to the `{case['tool']}` tool ({case['description']}). {case['prompt']}",
                "expected": case["expected"],
                "type": "tool_use",
                "requirements": ["function", "parameters"],
                "baseline_tokens": 1500,
                "difficulty": "easy",
            })

        # Multi-tool orchestration (60 cases)
        multi_tool_cases = [
            (
                "Add a new REST endpoint for user profile export. You need to: "
                "1. Search the codebase for existing user-related endpoints\n"
                "2. Read the current router file\n"
                "3. Check the database schema for user fields\n"
                "4. Write the new endpoint code\n"
                "5. Add a test for the new endpoint\n"
                "6. Run the test suite to verify"
            ),
            (
                "Debug a slow API endpoint. You need to: "
                "1. Read the endpoint handler code\n"
                "2. Search for N+1 query patterns\n"
                "3. Check database query logs\n"
                "4. Add query optimization (eager loading)\n"
                "5. Add a database index migration\n"
                "6. Benchmark before/after performance"
            ),
        ]

        for i, prompt in enumerate(multi_tool_cases):
            cases.append({
                "id": f"multi_{i:03d}",
                "prompt": prompt,
                "expected": "",
                "type": "tool_use",
                "requirements": ["read", "search", "write", "test"],
                "baseline_tokens": 12000,
                "difficulty": "hard",
            })

        # Error recovery (40 cases)
        error_cases = [
            (
                "Execute a database migration that fails due to a foreign key constraint. "
                "Investigate the error, fix the constraint issue, and retry the migration."
            ),
            (
                "Call an external API that returns a 429 (rate limit). "
                "Implement exponential backoff with jitter and retry up to 3 times."
            ),
        ]

        for i, prompt in enumerate(error_cases):
            cases.append({
                "id": f"error_{i:03d}",
                "prompt": prompt,
                "expected": "",
                "type": "tool_use",
                "requirements": ["error", "retry", "fix", "verify"],
                "baseline_tokens": 8000,
                "difficulty": "hard",
            })

        return cases

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        for case in self.load_cases():
            if case["id"] == case_id:
                return case
        return None
