"""CLI for LLM Bench Kit."""

from __future__ import annotations

import asyncio
import os
import sys

import click

from .runner import BenchmarkRunner
from .benchmarks import CodeGeneration, Reasoning, ToolUse
from .providers import ClaudeProvider, OpenAIProvider, MiMoProvider


@click.group()
def main():
    """LLM Bench Kit — comprehensive model evaluation toolkit."""


@main.command()
@click.option("--model", "-m", required=True, help="Model ID to benchmark")
@click.option("--provider", "-p", default="claude", type=click.Choice(["claude", "openai", "mimo"]), help="Provider type")
@click.option("--category", "-c", default="all", type=click.Choice(["all", "code_generation", "reasoning", "tool_use"]), help="Benchmark category")
@click.option("--api-key", envvar="API_KEY", help="API key (or use env var)")
def run(model: str, provider: str, category: str, api_key: str | None):
    """Run benchmarks against a single model."""

    providers = {
        "claude": ClaudeProvider,
        "openai": OpenAIProvider,
        "mimo": MiMoProvider,
    }

    benchmarks = {
        "code_generation": [CodeGeneration()],
        "reasoning": [Reasoning()],
        "tool_use": [ToolUse()],
        "all": [CodeGeneration(), Reasoning(), ToolUse()],
    }

    prov = providers[provider](model=model, api_key=api_key)
    runner = BenchmarkRunner()

    async def _run():
        for bench in benchmarks[category]:
            result = await runner.run_async(bench, prov)
            click.echo(f"\n{bench.name}:")
            click.echo(f"  Score: {result.score:.2%}")
            click.echo(f"  Passed: {result.passed}/{result.total_cases}")
            click.echo(f"  Tokens: {result.tokens_used:,}")
            click.echo(f"  Duration: {result.duration_seconds:.1f}s")

    asyncio.run(_run())


@main.command()
@click.option("--models", "-m", required=True, help="Comma-separated model IDs")
@click.option("--category", "-c", default="all", type=click.Choice(["all", "code_generation", "reasoning", "tool_use"]))
@click.option("--api-key", envvar="API_KEY", help="API key")
def compare(models: str, category: str, api_key: str | None):
    """Compare multiple models on the same benchmark."""

    model_list = [m.strip() for m in models.split(",")]

    # Auto-detect provider from model name
    def guess_provider(model: str):
        if "claude" in model.lower() or "opus" in model.lower() or "sonnet" in model.lower() or "haiku" in model.lower():
            return ClaudeProvider(model=model, api_key=api_key)
        if "gpt" in model.lower():
            return OpenAIProvider(model=model, api_key=api_key)
        if "mimo" in model.lower():
            return MiMoProvider(model=model, api_key=api_key)
        return OpenAIProvider(model=model, api_key=api_key)

    providers = [guess_provider(m) for m in model_list]

    benchmarks = {
        "all": [CodeGeneration(), Reasoning(), ToolUse()],
        "code_generation": [CodeGeneration()],
        "reasoning": [Reasoning()],
        "tool_use": [ToolUse()],
    }[category]

    runner = BenchmarkRunner()

    async def _compare():
        results = await runner.compare(benchmarks, providers)
        runner.print_comparison(results)

    asyncio.run(_compare())


if __name__ == "__main__":
    main()
