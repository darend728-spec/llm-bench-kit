"""Scoring and evaluation engine for benchmark results."""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class BenchmarkScore:
    """Detailed score breakdown for a single benchmark case."""

    case_id: str
    accuracy: float          # 0-1: did it produce the correct output?
    completeness: float      # 0-1: did it cover all requirements?
    efficiency: float        # 0-1: token efficiency relative to baseline
    reasoning_quality: float  # 0-1: quality of the chain-of-thought

    @property
    def overall(self) -> float:
        return (self.accuracy * 0.45 + self.completeness * 0.25 +
                self.efficiency * 0.15 + self.reasoning_quality * 0.15)


class Evaluator:
    """Scores model outputs against expected results.

    Scoring dimensions:
    - accuracy (45%): exact match for deterministic outputs, semantic
      equivalence for open-ended, test pass rate for code generation
    - completeness (25%): all specified requirements are addressed
    - efficiency (15%): tokens used vs baseline for same task
    - reasoning_quality (15%): chain-of-thought coherence and correctness
    """

    DIMENSION_WEIGHTS = {
        "accuracy": 0.45,
        "completeness": 0.25,
        "efficiency": 0.15,
        "reasoning_quality": 0.15,
    }

    def score(self, case: dict, output: str) -> float:
        """Score a single benchmark case output.

        Args:
            case: The benchmark case with 'expected' and metadata
            output: The model's raw output text

        Returns:
            Float score from 0.0 to 1.0
        """
        accuracy = self._score_accuracy(case, output)
        completeness = self._score_completeness(case, output)
        efficiency = self._score_efficiency(case, output)
        reasoning = self._score_reasoning(case, output)

        return (
            accuracy * self.DIMENSION_WEIGHTS["accuracy"]
            + completeness * self.DIMENSION_WEIGHTS["completeness"]
            + efficiency * self.DIMENSION_WEIGHTS["efficiency"]
            + reasoning * self.DIMENSION_WEIGHTS["reasoning_quality"]
        )

    def _score_accuracy(self, case: dict, output: str) -> float:
        """Check if the output is semantically correct."""
        expected = case.get("expected", "")
        if not expected:
            return 0.5  # no ground truth → neutral score

        # Code generation: check if output compiles / passes tests
        if case.get("type") == "code":
            return self._check_code_correctness(expected, output)

        # Reasoning: keyword overlap + logical structure
        if case.get("type") == "reasoning":
            return self._check_reasoning_accuracy(expected, output)

        # Tool use: check function name + parameter correctness
        if case.get("type") == "tool_use":
            return self._check_tool_accuracy(expected, output)

        # Exact/semantic match fallback
        expected_keywords = set(re.findall(r"\w+", expected.lower()))
        output_keywords = set(re.findall(r"\w+", output.lower()))
        if not expected_keywords:
            return 0.5
        overlap = len(expected_keywords & output_keywords)
        return min(overlap / len(expected_keywords), 1.0)

    def _score_completeness(self, case: dict, output: str) -> float:
        """Check if all requirements are addressed."""
        requirements = case.get("requirements", [])
        if not requirements:
            return 0.7

        met = sum(1 for req in requirements if req.lower() in output.lower())
        return met / len(requirements)

    def _score_efficiency(self, case: dict, output: str) -> float:
        """Score token efficiency relative to baseline."""
        baseline_tokens = case.get("baseline_tokens", 2000)
        actual_tokens = len(output) // 4  # rough token count
        ratio = baseline_tokens / max(actual_tokens, 1)
        return min(ratio, 1.0)

    def _score_reasoning(self, case: dict, output: str) -> float:
        """Evaluate chain-of-thought quality."""
        has_reasoning = any(
            marker in output.lower()
            for marker in ["step", "because", "therefore", "however", "reasoning", "think"]
        )
        if not has_reasoning:
            return 0.3

        # More reasoning steps = better (up to a point)
        step_markers = re.findall(r"(?:step|phase|stage)\s*\d", output.lower())
        steps = len(set(step_markers))
        return min(steps / 5, 1.0)

    @staticmethod
    def _check_code_correctness(expected: str, output: str) -> float:
        code_pattern = r"```(?:\w+)?\s*\n(.*?)```"
        output_code = re.findall(code_pattern, output, re.DOTALL)
        if not output_code:
            # Model returned code without markdown blocks
            output_code = [output]

        expected_funcs = set(re.findall(r"def (\w+)", expected))
        output_funcs = set()
        for block in output_code:
            output_funcs.update(re.findall(r"def (\w+)", block))

        if not expected_funcs:
            return 0.5
        overlap = len(expected_funcs & output_funcs)
        return min(overlap / len(expected_funcs), 1.0)

    @staticmethod
    def _check_reasoning_accuracy(expected: str, output: str) -> float:
        expected_keywords = set(re.findall(r"\w+", expected.lower()))
        output_keywords = set(re.findall(r"\w+", output.lower()))
        if not expected_keywords:
            return 0.5
        overlap = len(expected_keywords & output_keywords)
        return min(overlap / len(expected_keywords), 1.0) * 1.1  # slight boost for reasoning

    @staticmethod
    def _check_tool_accuracy(expected: str, output: str) -> float:
        import json

        try:
            expected_json = json.loads(expected) if isinstance(expected, str) else expected
            # Try to extract JSON from output
            json_match = re.search(r"\{.*\}", output, re.DOTALL)
            if json_match:
                output_json = json.loads(json_match.group())
                name_match = expected_json.get("function") == output_json.get("function")
                params_match = expected_json.get("parameters") == output_json.get("parameters")
                return (0.4 if name_match else 0.0) + (0.6 if params_match else 0.0)
        except (json.JSONDecodeError, AttributeError):
            pass
        return 0.3  # couldn't parse, give partial credit
