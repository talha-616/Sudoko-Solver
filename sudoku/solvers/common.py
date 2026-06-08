from __future__ import annotations

import time

from sudoku.board import ALL_PEERS, CELLS, candidates_for, copy_grid, is_solved
from sudoku.metrics import SolverMetrics, SolverResult


def initial_domains(grid: list[list[int]]) -> dict[tuple[int, int], set[int]]:
    return {cell: candidates_for(grid, *cell) for cell in CELLS}


def clone_domains(domains: dict[tuple[int, int], set[int]]) -> dict[tuple[int, int], set[int]]:
    return {cell: values.copy() for cell, values in domains.items()}


def record_state(history: list[list[list[int]]], grid: list[list[int]]) -> None:
    history.append(copy_grid(grid))


def build_result(
    algorithm: str,
    puzzle: list[list[int]],
    solution: list[list[int]],
    metrics: SolverMetrics,
    history: list[list[list[int]]],
    started_at: float,
) -> SolverResult:
    metrics.time_ms = (time.perf_counter() - started_at) * 1000
    metrics.solved = is_solved(solution)
    metrics.optimality = 100.0 if metrics.solved else 0.0
    return SolverResult(
        algorithm=algorithm,
        puzzle=copy_grid(puzzle),
        solution=copy_grid(solution),
        metrics=metrics,
        history=history,
    )


def select_unassigned_cell(
    grid: list[list[int]],
    domains: dict[tuple[int, int], set[int]] | None = None,
    use_degree: bool = False,
) -> tuple[int, int] | None:
    empty = [(r, c) for r, c in CELLS if grid[r][c] == 0]
    if not empty:
        return None

    def key(cell: tuple[int, int]) -> tuple[int, int]:
        if domains:
            domain_size = len(domains[cell])
        else:
            domain_size = len(candidates_for(grid, *cell))
        degree = sum(1 for peer in ALL_PEERS[cell] if grid[peer[0]][peer[1]] == 0)
        return (domain_size, -degree if use_degree else 0)

    return min(empty, key=key)


def ordered_values(
    grid: list[list[int]],
    row: int,
    col: int,
    domains: dict[tuple[int, int], set[int]] | None = None,
) -> list[int]:
    values = domains[(row, col)] if domains else candidates_for(grid, row, col)
    return sorted(values)
