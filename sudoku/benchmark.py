from __future__ import annotations

from sudoku.metrics import CompetitiveResult
from sudoku.solvers import SOLVERS


def run_all_algorithms(puzzle: list[list[int]], include_history: bool = False):
    results = []
    for name, solver in SOLVERS.items():
        results.append(solver(puzzle, record_history=include_history))
    return results


def run_competitive_race(
    puzzle: list[list[int]],
    agent_one_name: str,
    agent_two_name: str,
    include_history: bool = False,
) -> CompetitiveResult:
    agent_one = SOLVERS[agent_one_name](puzzle, record_history=include_history)
    agent_two = SOLVERS[agent_two_name](puzzle, record_history=include_history)
    winner, reason = _evaluate_race(agent_one, agent_two)
    return CompetitiveResult(
        agent_one=agent_one,
        agent_two=agent_two,
        winner=winner,
        reason=reason,
    )


def _evaluate_race(agent_one, agent_two) -> tuple[str, str]:
    one = agent_one.metrics
    two = agent_two.metrics

    if one.solved and not two.solved:
        return (
            agent_one.algorithm,
            f"{agent_one.algorithm} wins because it found a valid solution while {agent_two.algorithm} did not.",
        )
    if two.solved and not one.solved:
        return (
            agent_two.algorithm,
            f"{agent_two.algorithm} wins because it found a valid solution while {agent_one.algorithm} did not.",
        )

    one_score = (round(one.time_ms, 4), one.states_explored, one.backtracks)
    two_score = (round(two.time_ms, 4), two.states_explored, two.backtracks)

    if one_score == two_score:
        return (
            "Tie",
            (
                f"Both agents matched on the main metrics: {one.time_ms:.2f} ms, "
                f"{one.states_explored} states, and {one.backtracks} backtracks."
            ),
        )

    if one_score < two_score:
        faster, slower = agent_one, agent_two
    else:
        faster, slower = agent_two, agent_one

    reasons = []
    if round(faster.metrics.time_ms, 4) != round(slower.metrics.time_ms, 4):
        reasons.append(f"solved faster ({faster.metrics.time_ms:.2f} ms vs {slower.metrics.time_ms:.2f} ms)")
    if faster.metrics.states_explored != slower.metrics.states_explored:
        reasons.append(
            f"explored fewer states ({faster.metrics.states_explored} vs {slower.metrics.states_explored})"
        )
    if faster.metrics.backtracks != slower.metrics.backtracks:
        reasons.append(f"needed fewer backtracks ({faster.metrics.backtracks} vs {slower.metrics.backtracks})")

    if not reasons:
        reasons.append("edged ahead on the combined race metrics")

    return faster.algorithm, f"{faster.algorithm} wins because it " + " and ".join(reasons) + "."
