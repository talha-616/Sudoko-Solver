from sudoku.solvers.ac3_mrv import solve_with_ac3_mrv
from sudoku.solvers.backtracking import solve_with_backtracking
from sudoku.solvers.forward_checking import solve_with_forward_checking
from sudoku.solvers.local_search import solve_with_local_search


SOLVERS = {
    "Backtracking": solve_with_backtracking,
    "AC-3 + MRV": solve_with_ac3_mrv,
    "Forward Checking": solve_with_forward_checking,
    "Local Search": solve_with_local_search,
}
