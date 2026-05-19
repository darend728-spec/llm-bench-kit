"""LLM Bench Kit — Comprehensive model evaluation toolkit."""

from .runner import BenchmarkRunner
from .evaluator import Evaluator, BenchmarkScore

__version__ = "0.2.0"
__all__ = ["BenchmarkRunner", "Evaluator", "BenchmarkScore"]
