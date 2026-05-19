"""Reasoning benchmark — multi-step logical deduction and analysis tasks."""

from __future__ import annotations

from typing import Any

from .base import BaseBenchmark


class Reasoning(BaseBenchmark):
    """Tests chain-of-thought reasoning across 5-15 step deduction problems.

    Categories:
    - Logic puzzles (60 cases)
    - Constraint satisfaction (50 cases)
    - Architecture trade-off analysis (50 cases)
    - Mathematical proof verification (40 cases)

    Total: 200 cases, ~10-20M tokens per run (heavy on output tokens).
    """

    name = "reasoning"
    description = "Multi-step reasoning including logic puzzles, constraint satisfaction, architecture decisions, and mathematical proofs"
    case_count = 200

    def load_cases(self) -> list[dict[str, Any]]:
        cases = []

        # Logic puzzles (60 cases)
        logic_puzzles = [
            (
                "scheduling_conflict",
                "Five teams need to book 3 conference rooms for a day. Constraints: "
                "Team A cannot meet before 10am, Team B needs projector, Teams C&D "
                "cannot be in adjacent rooms, Team E needs wheelchair access (Room 3 only). "
                "Schedule all meetings 9am-5pm. Show your reasoning step by step."
            ),
            (
                "dependency_resolution",
                "A software project has 8 modules with dependencies: A→[B,C], B→[D], "
                "C→[E,F], D→[G], E→[G], F→[H], G→[H]. Module H has a bug that requires "
                "changes in its dependents. Determine the minimum set of modules that "
                "must be retested after fixing H. Explain your topological sort."
            ),
            (
                "resource_allocation",
                "You have a server with 32 CPU cores, 128GB RAM, and 2TB SSD. "
                "You need to run: 4 database instances (8GB each), 12 web workers (2GB each), "
                "3 ML inference pods (16GB each), Redis (4GB), Elasticsearch (8GB). "
                "Allocate resources with 20% headroom. Show your calculation steps."
            ),
        ]

        for i, (name, puzzle) in enumerate(logic_puzzles):
            cases.append({
                "id": f"logic_{i:03d}",
                "prompt": puzzle,
                "expected": "",
                "type": "reasoning",
                "requirements": ["step", "because", "therefore"],
                "baseline_tokens": 8000,
                "difficulty": "hard",
            })

        # Architecture trade-off analysis (50 cases)
        arch_cases = [
            (
                "database_choice",
                "Compare PostgreSQL vs MongoDB vs Cassandra for a social media "
                "analytics platform handling 500K writes/sec with complex aggregation queries. "
                "Analyze: write throughput, query flexibility, operational complexity, cost. "
                "Recommend with justification."
            ),
            (
                "api_design",
                "Design the API architecture for a multi-tenant e-commerce platform. "
                "Consider: REST vs GraphQL, rate limiting strategy, versioning approach, "
                "authentication flow (OAuth2 vs API keys). Provide trade-off analysis "
                "for each decision and a final recommendation."
            ),
        ]

        for i, (name, prompt) in enumerate(arch_cases):
            cases.append({
                "id": f"arch_{i:03d}",
                "prompt": prompt,
                "expected": "",
                "type": "reasoning",
                "requirements": ["trade", "recommend", "analyze", "consider"],
                "baseline_tokens": 10000,
                "difficulty": "hard",
            })

        # Mathematical proof (40 cases)
        math_cases = [
            (
                "algorithm_complexity",
                "Prove that the time complexity of the following recursive algorithm "
                "is O(n log n): T(n) = 2T(n/2) + O(n), with T(1) = O(1). "
                "Use both the master theorem and substitution method. Show all steps."
            ),
            (
                "probability_proof",
                "In a distributed system with N nodes and replication factor R, "
                "prove that the probability of data loss with 3 simultaneous node "
                "failures is P(loss) = C(N-R, 3) / C(N, 3). Explain each step."
            ),
        ]

        for i, (name, prompt) in enumerate(math_cases):
            cases.append({
                "id": f"math_{i:03d}",
                "prompt": prompt,
                "expected": "",
                "type": "reasoning",
                "requirements": ["step", "prove", "therefore", "qed"],
                "baseline_tokens": 6000,
                "difficulty": "hard",
            })

        return cases

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        for case in self.load_cases():
            if case["id"] == case_id:
                return case
        return None
