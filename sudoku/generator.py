from __future__ import annotations

import random

from sudoku.board import CELLS, candidates_for, copy_grid, is_solved


DIFFICULTY_PREFILLS = {
    "Easy": 40,
    "Medium": 33,
    "Hard": 28,
    "Expert": 24,
}


def generate_full_solution(rng: random.Random | None = None) -> list[list[int]]:
    rng = rng or random.Random()
    grid = [[0 for _ in range(9)] for _ in range(9)]

    def fill() -> bool:
        empties = [(r, c) for r in range(9) for c in range(9) if grid[r][c] == 0]
        if not empties:
            return True
        row, col = min(empties, key=lambda cell: len(candidates_for(grid, *cell)))
        options = list(candidates_for(grid, row, col))
        rng.shuffle(options)
        for value in options:
            grid[row][col] = value
            if fill():
                return True
            grid[row][col] = 0
        return False

    fill()
    return grid


def count_solutions(grid: list[list[int]], limit: int = 2) -> int:
    board = copy_grid(grid)
    count = 0

    def solve() -> None:
        nonlocal count
        if count >= limit:
            return
        empties = [(r, c) for r in range(9) for c in range(9) if board[r][c] == 0]
        if not empties:
            count += 1
            return
        row, col = min(empties, key=lambda cell: len(candidates_for(board, *cell)))
        for value in sorted(candidates_for(board, row, col)):
            board[row][col] = value
            solve()
            board[row][col] = 0

    solve()
    return count


def make_puzzle(difficulty: str, rng: random.Random | None = None) -> tuple[list[list[int]], list[list[int]]]:
    rng = rng or random.Random()
    solution = generate_full_solution(rng)
    puzzle = copy_grid(solution)
    target_prefills = DIFFICULTY_PREFILLS[difficulty]
    cells = CELLS[:]
    rng.shuffle(cells)

    for row, col in cells:
        if sum(1 for r, c in CELLS if puzzle[r][c] != 0) <= target_prefills:
            break
        backup = puzzle[row][col]
        puzzle[row][col] = 0
        if count_solutions(puzzle, limit=2) != 1:
            puzzle[row][col] = backup

    return puzzle, solution


def validate_generated_pair(puzzle: list[list[int]], solution: list[list[int]]) -> bool:
    for row in range(9):
        for col in range(9):
            if puzzle[row][col] and puzzle[row][col] != solution[row][col]:
                return False
    return is_solved(solution)
