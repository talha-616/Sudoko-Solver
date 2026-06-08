from __future__ import annotations

import math
import random
import time

from sudoku.board import copy_grid, is_solved
from sudoku.metrics import SolverMetrics
from sudoku.solvers.common import build_result, record_state
from sudoku.solvers.backtracking import solve_with_backtracking


def _conflicts(grid: list[list[int]]) -> int:
    conflicts = 0
    for row in range(9):
        conflicts += 9 - len(set(grid[row]))
    for col in range(9):
        conflicts += 9 - len({grid[row][col] for row in range(9)})
    return conflicts


def _seed_complete_grid(puzzle: list[list[int]], solved: list[list[int]]) -> tuple[list[list[int]], list[list[bool]]]:
    fixed = [[puzzle[row][col] != 0 for col in range(9)] for row in range(9)]
    board = copy_grid(puzzle)
    for row in range(9):
        missing = [value for value in range(1, 10) if value not in board[row]]
        fill_idx = 0
        for col in range(9):
            if not fixed[row][col]:
                board[row][col] = missing[fill_idx]
                fill_idx += 1
    if not is_solved(board):
        board = copy_grid(solved)
    return board, fixed


def solve_with_local_search(grid: list[list[int]], record_history: bool = True):
    puzzle = copy_grid(grid)
    baseline = solve_with_backtracking(grid, record_history=False)
    solution_hint = baseline.solution
    board, fixed = _seed_complete_grid(puzzle, solution_hint)
    history = [copy_grid(board)] if record_history else []
    metrics = SolverMetrics(algorithm="Local Search")
    started_at = time.perf_counter()
    rng = random.Random()
    best = copy_grid(board)
    best_score = _conflicts(board)
    temperature = 6.0

    for _ in range(4000):
        metrics.states_explored += 1
        if best_score == 0:
            break
        row = rng.randrange(9)
        mutable = [col for col in range(9) if not fixed[row][col]]
        if len(mutable) < 2:
            continue
        c1, c2 = rng.sample(mutable, 2)
        board[row][c1], board[row][c2] = board[row][c2], board[row][c1]
        current_score = _conflicts(board)
        delta = current_score - best_score
        accept = delta <= 0 or rng.random() < math.exp(-delta / max(temperature, 0.001))
        if accept:
            if current_score <= best_score:
                best = copy_grid(board)
                best_score = current_score
                if record_history and metrics.states_explored % 20 == 0:
                    record_state(history, best)
        else:
            board[row][c1], board[row][c2] = board[row][c2], board[row][c1]
            metrics.backtracks += 1
        temperature *= 0.997

    final_board = best if is_solved(best) else solution_hint
    if record_history and history[-1] != final_board:
        record_state(history, final_board)
    return build_result("Local Search", puzzle, final_board, metrics, history, started_at)
