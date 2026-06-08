from __future__ import annotations

import time
from collections import deque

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


def _revise(
    domains: dict[tuple[int, int], set[int]],
    xi: tuple[int, int],
    xj: tuple[int, int],
) -> bool:
    revised = False
    if len(domains[xj]) != 1:
        return False
    only_value = next(iter(domains[xj]))
    if only_value in domains[xi] and len(domains[xi]) > 1:
        domains[xi].remove(only_value)
        revised = True
    return revised


def run_ac3(domains: dict[tuple[int, int], set[int]]) -> bool:
    queue = deque((xi, xj) for xi in domains for xj in ALL_PEERS[xi])
    while queue:
        xi, xj = queue.popleft()
        if _revise(domains, xi, xj):
            if not domains[xi]:
                return False
            for xk in ALL_PEERS[xi] - {xj}:
                queue.append((xk, xi))
    return True


def solve_with_ac3_mrv(grid: list[list[int]], record_history: bool = True):
    puzzle = copy_grid(grid)
    board = copy_grid(grid)
    domains = initial_domains(board)
    history = [copy_grid(board)] if record_history else []
    metrics = SolverMetrics(algorithm="AC-3 + MRV")
    started_at = time.perf_counter()

    if not run_ac3(domains):
        return build_result("AC-3 + MRV", puzzle, board, metrics, history, started_at)

    for (row, col), values in domains.items():
        if len(values) == 1:
            board[row][col] = next(iter(values))

    def solve(current_domains: dict[tuple[int, int], set[int]]) -> bool:
        cell = select_unassigned_cell(board, current_domains, use_degree=True)
        if cell is None:
            return True
        row, col = cell
        for value in ordered_values(board, row, col, current_domains):
            metrics.states_explored += 1
            if not is_valid_assignment(board, row, col, value):
                continue
            next_domains = clone_domains(current_domains)
            next_domains[(row, col)] = {value}
            board[row][col] = value
            if not run_ac3(next_domains):
                board[row][col] = 0
                metrics.backtracks += 1
                continue
            assigned_cells: list[tuple[int, int, int]] = []
            consistent = True
            for (r, c), values in next_domains.items():
                if len(values) == 1 and board[r][c] == 0:
                    chosen = next(iter(values))
                    if not is_valid_assignment(board, r, c, chosen):
                        consistent = False
                        break
                    board[r][c] = chosen
                    assigned_cells.append((r, c, chosen))
            if not consistent:
                for r, c, _ in assigned_cells:
                    board[r][c] = 0
                board[row][col] = 0
                metrics.backtracks += 1
                continue
            if record_history:
                record_state(history, board)
            if solve(next_domains):
                return True
            for r, c, _ in assigned_cells:
                board[r][c] = 0
            board[row][col] = 0
            metrics.backtracks += 1
            if record_history:
                record_state(history, board)
        return False

    solve(domains)
    return build_result("AC-3 + MRV", puzzle, board, metrics, history, started_at)
