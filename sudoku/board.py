from __future__ import annotations

from itertools import product


SIZE = 9
BOX = 3
DIGITS = set(range(1, 10))
CELLS = [(row, col) for row, col in product(range(SIZE), repeat=2)]


def copy_grid(grid: list[list[int]]) -> list[list[int]]:
    return [row[:] for row in grid]


def row_values(grid: list[list[int]], row: int) -> set[int]:
    return {value for value in grid[row] if value}


def col_values(grid: list[list[int]], col: int) -> set[int]:
    return {grid[row][col] for row in range(SIZE) if grid[row][col]}


def box_values(grid: list[list[int]], row: int, col: int) -> set[int]:
    start_row = (row // BOX) * BOX
    start_col = (col // BOX) * BOX
    values = set()
    for r in range(start_row, start_row + BOX):
        for c in range(start_col, start_col + BOX):
            if grid[r][c]:
                values.add(grid[r][c])
    return values


def candidates_for(grid: list[list[int]], row: int, col: int) -> set[int]:
    if grid[row][col]:
        return {grid[row][col]}
    used = row_values(grid, row) | col_values(grid, col) | box_values(grid, row, col)
    return DIGITS - used


def find_empty_cells(grid: list[list[int]]) -> list[tuple[int, int]]:
    return [(row, col) for row, col in CELLS if grid[row][col] == 0]


def is_valid_assignment(grid: list[list[int]], row: int, col: int, value: int) -> bool:
    if value in row_values(grid, row):
        return False
    if value in col_values(grid, col):
        return False
    if value in box_values(grid, row, col):
        return False
    return True


def is_complete(grid: list[list[int]]) -> bool:
    return all(grid[row][col] != 0 for row, col in CELLS)


def is_solved(grid: list[list[int]]) -> bool:
    for row in range(SIZE):
        if set(grid[row]) != DIGITS:
            return False
    for col in range(SIZE):
        if {grid[row][col] for row in range(SIZE)} != DIGITS:
            return False
    for start_row in range(0, SIZE, BOX):
        for start_col in range(0, SIZE, BOX):
            block = {
                grid[row][col]
                for row in range(start_row, start_row + BOX)
                for col in range(start_col, start_col + BOX)
            }
            if block != DIGITS:
                return False
    return True


def peers_of(row: int, col: int) -> set[tuple[int, int]]:
    peers = {(row, c) for c in range(SIZE) if c != col}
    peers |= {(r, col) for r in range(SIZE) if r != row}
    start_row = (row // BOX) * BOX
    start_col = (col // BOX) * BOX
    for r in range(start_row, start_row + BOX):
        for c in range(start_col, start_col + BOX):
            if (r, c) != (row, col):
                peers.add((r, c))
    return peers


ALL_PEERS = {cell: peers_of(*cell) for cell in CELLS}
