import unittest

from sudoku.board import is_solved
from sudoku.benchmark import run_competitive_race
from sudoku.generator import make_puzzle, validate_generated_pair
from sudoku.solvers.ac3_mrv import solve_with_ac3_mrv
from sudoku.solvers.backtracking import solve_with_backtracking
from sudoku.solvers.forward_checking import solve_with_forward_checking


class SudokuProjectTests(unittest.TestCase):
    def test_generated_puzzle_matches_solution(self):
        puzzle, solution = make_puzzle("Medium")
        self.assertTrue(validate_generated_pair(puzzle, solution))

    def test_backtracking_solves_puzzle(self):
        puzzle, _ = make_puzzle("Easy")
        result = solve_with_backtracking(puzzle, record_history=False)
        self.assertTrue(is_solved(result.solution))

    def test_ac3_and_forward_checking_solve_puzzle(self):
        puzzle, _ = make_puzzle("Hard")
        ac3_result = solve_with_ac3_mrv(puzzle, record_history=False)
        fc_result = solve_with_forward_checking(puzzle, record_history=False)
        self.assertTrue(is_solved(ac3_result.solution))
        self.assertTrue(is_solved(fc_result.solution))

    def test_competitive_mode_returns_winner_and_reason(self):
        puzzle, _ = make_puzzle("Medium")
        race = run_competitive_race(puzzle, "Backtracking", "AC-3 + MRV", include_history=False)
        self.assertIn(race.winner, {"Backtracking", "AC-3 + MRV", "Tie"})
        self.assertTrue(race.reason)
        self.assertTrue(is_solved(race.agent_one.solution))
        self.assertTrue(is_solved(race.agent_two.solution))


if __name__ == "__main__":
    unittest.main()
