from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SolverMetrics:
    algorithm: str
    time_ms: float = 0.0
    states_explored: int = 0
    backtracks: int = 0
    solved: bool = False
    optimality: float = 0.0


@dataclass
class SolverResult:
    algorithm: str
    puzzle: list[list[int]]
    solution: list[list[int]]
    metrics: SolverMetrics
    history: list[list[list[int]]] = field(default_factory=list)


@dataclass
class CompetitiveResult:
    agent_one: SolverResult
    agent_two: SolverResult
    winner: str
    reason: str
