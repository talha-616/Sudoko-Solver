from __future__ import annotations

import time

from sudoku.board import ALL_PEERS, copy_grid, is_valid_assignment
from sudoku.metrics import SolverMetrics
from sudoku.solvers.common import (
    build_result,
    clone_domains,
    initial_domains,
    ordered_values,
    record_state,
    select_unassigned_cell,
)


def _propagate(
    board: list[list[int]],
    domains: dict[tuple[int, int], set[int]],
    row: int,
    col: int,
    value: int,
) -> bool:
    domains[(row, col)] = {value}
    for peer in ALL_PEERS[(row, col)]:
        if board[peer[0]][peer[1]] == 0 and value in domains[peer]:
            domains[peer].remove(value)
            if not domains[peer]:
                return False
    return True


def solve_with_forward_checking(grid: list[list[int]], record_history: bool = True):
    puzzle = copy_grid(grid)
    board = copy_grid(grid)
    domains = initial_domains(board)
    history = [copy_grid(board)] if record_history else []
    metrics = SolverMetrics(algorithm="Forward Checking")
    started_at = time.perf_counter()

    def solve(current_domains: dict[tuple[int, int], set[int]]) -> bool:
        cell = select_unassigned_cell(board, current_domains)
        if cell is None:
            return True
        row, col = cell
        for value in ordered_values(board, row, col, current_domains):
            metrics.states_explored += 1
            if not is_valid_assignment(board, row, col, value):
                continue
            next_domains = clone_domains(current_domains)
            board[row][col] = value
            if not _propagate(board, next_domains, row, col, value):
                board[row][col] = 0
                metrics.backtracks += 1
                continue
            if record_history:
                record_state(history, board)
            if solve(next_domains):
                return True
            board[row][col] = 0
            metrics.backtracks += 1
            if record_history:
                record_state(history, board)
        return False

    solve(domains)
    return build_result("Forward Checking", puzzle, board, metrics, history, started_at)
