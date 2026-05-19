"""Benchmark runner — orchestrates test execution across models and categories."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import Any

from .evaluator import Evaluator, BenchmarkScore
from .providers.base import BaseProvider
from .benchmarks.base import BaseBenchmark


@dataclass
class RunResult:
    """Result of a single benchmark run."""

    model: str
    category: str
    score: float
    total_cases: int
    passed: int
    failed: int
    tokens_used: int
    duration_seconds: float
    details: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class ComparisonResult:
    """Comparison across multiple models for a single benchmark category."""

    category: str
    model_scores: dict[str, float]
    model_tokens: dict[str, int]
    winner: str
    total_tokens: int


class BenchmarkRunner:
    """Orchestrates benchmark execution across providers.

    Handles parallel execution of test cases, token tracking,
    and structured scoring across all benchmark categories.
    """

    def __init__(self, max_concurrency: int = 10) -> None:
        self.max_concurrency = max_concurrency
        self.evaluator = Evaluator()

    def run(self, benchmark: BaseBenchmark, provider: BaseProvider) -> RunResult:
        """Run a single benchmark category against one model (sync)."""
        return asyncio.run(self.run_async(benchmark, provider))

    async def run_async(self, benchmark: BaseBenchmark, provider: BaseProvider) -> RunResult:
        """Run a single benchmark category against one model (async)."""
        cases = benchmark.load_cases()
        total_tokens = 0
        passed = 0
        details: list[dict[str, Any]] = []

        start = time.monotonic()

        semaphore = asyncio.Semaphore(self.max_concurrency)

        async def run_case(case: dict[str, Any], idx: int) -> dict[str, Any]:
            async with semaphore:
                try:
                    output = await provider.complete(case["prompt"])
                    score = self.evaluator.score(case, output)
                    nonlocal total_tokens
                    total_tokens += provider.estimate_tokens(case["prompt"], output)
                    nonlocal passed
                    if score >= 0.7:
                        passed += 1
                    return {"case_id": idx, "score": score, "tokens": provider.estimate_tokens(case["prompt"], output), "err": None}
                except Exception as exc:
                    return {"case_id": idx, "score": 0.0, "tokens": 0, "err": str(exc)}

        tasks = [run_case(case, i) for i, case in enumerate(cases)]
        details = await asyncio.gather(*tasks)

        elapsed = time.monotonic() - start
        avg_score = sum(d["score"] for d in details) / len(details) if details else 0.0

        return RunResult(
            model=provider.model,
            category=benchmark.name,
            score=avg_score,
            total_cases=len(cases),
            passed=passed,
            failed=len(cases) - passed,
            tokens_used=total_tokens,
            duration_seconds=elapsed,
            details=list(details),
        )

    async def compare(
        self,
        benchmarks: list[BaseBenchmark],
        providers: list[BaseProvider],
    ) -> list[ComparisonResult]:
        """Run benchmarks across multiple models and produce comparison."""
        results: list[ComparisonResult] = []

        for bench in benchmarks:
            model_scores: dict[str, float] = {}
            model_tokens: dict[str, int] = {}
            total_tokens = 0

            for provider in providers:
                result = await self.run_async(bench, provider)
                model_scores[provider.model] = result.score
                model_tokens[provider.model] = result.tokens_used
                total_tokens += result.tokens_used

            winner = max(model_scores, key=model_scores.get)
            results.append(ComparisonResult(
                category=bench.name,
                model_scores=model_scores,
                model_tokens=model_tokens,
                winner=winner,
                total_tokens=total_tokens,
            ))

        return results

    def print_comparison(self, results: list[ComparisonResult]) -> None:
        """Pretty-print comparison results as a table."""
        from tabulate import tabulate

        headers = ["Category"] + list(results[0].model_scores.keys()) + ["Winner"]
        rows = []
        for r in results:
            row = [r.category]
            for model in r.model_scores:
                row.append(f"{r.model_scores[model]:.1%}")
            row.append(r.winner)
            rows.append(row)

        print(tabulate(rows, headers=headers, tablefmt="grid"))
        print(f"\nTotal tokens consumed: {sum(r.total_tokens for r in results):,}")
