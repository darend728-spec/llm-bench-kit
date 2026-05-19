"""Tests for the benchmark runner."""

import pytest
from llm_bench import BenchmarkRunner
from llm_bench.benchmarks import CodeGeneration, Reasoning
from llm_bench.providers.base import BaseProvider


class MockProvider(BaseProvider):
    """Mock provider for testing — returns deterministic responses."""

    base_url = "https://mock.example.com"
    api_key_env = "MOCK_KEY"

    async def complete(self, prompt: str, system: str | None = None, **kwargs) -> str:
        return f"Mock response to: {prompt[:50]}..."

    def estimate_tokens(self, prompt: str, response: str) -> int:
        return len(prompt) // 3 + len(response) // 3


def test_runner_initialization():
    runner = BenchmarkRunner()
    assert runner.max_concurrency == 10


@pytest.mark.asyncio
async def test_single_benchmark_run():
    runner = BenchmarkRunner()
    provider = MockProvider(model="mock-model")
    bench = CodeGeneration()

    result = await runner.run_async(bench, provider)
    assert result.model == "mock-model"
    assert result.category == "code_generation"
    assert result.total_cases > 0
    assert result.tokens_used > 0


@pytest.mark.asyncio
async def test_compare_models():
    runner = BenchmarkRunner()
    p1 = MockProvider(model="mock-a")
    p2 = MockProvider(model="mock-b")
    bench = Reasoning()

    results = await runner.compare([bench], [p1, p2])
    assert len(results) == 1
    assert results[0].category == "reasoning"
    assert len(results[0].model_scores) == 2


def test_mock_provider():
    provider = MockProvider(model="test")
    assert provider.model == "test"


@pytest.mark.asyncio
async def test_mock_provider_complete():
    provider = MockProvider(model="test")
    result = await provider.complete("Hello")
    assert "Mock response" in result


def test_benchmark_loads_cases():
    bench = CodeGeneration()
    cases = bench.load_cases()
    assert len(cases) > 0
    assert "prompt" in cases[0]
    assert "type" in cases[0]
