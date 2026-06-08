from __future__ import annotations

import time

from sudoku.board import copy_grid, is_valid_assignment
from sudoku.metrics import SolverMetrics
from sudoku.solvers.common import build_result, ordered_values, record_state, select_unassigned_cell


def solve_with_backtracking(grid: list[list[int]], record_history: bool = True):
    puzzle = copy_grid(grid)
    board = copy_grid(grid)
    history = [copy_grid(board)] if record_history else []
    metrics = SolverMetrics(algorithm="Backtracking")
    started_at = time.perf_counter()

    def solve() -> bool:
        cell = select_unassigned_cell(board)
        if cell is None:
            return True
        row, col = cell
        for value in ordered_values(board, row, col):
            metrics.states_explored += 1
            if is_valid_assignment(board, row, col, value):
                board[row][col] = value
                if record_history:
                    record_state(history, board)
                if solve():
                    return True
                board[row][col] = 0
                metrics.backtracks += 1
                if record_history:
                    record_state(history, board)
        return False

    solve()
    return build_result("Backtracking", puzzle, board, metrics, history, started_at)
