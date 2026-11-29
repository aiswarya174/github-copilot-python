"""Compatibility wrapper for the legacy sudoku_logic module."""

from sudoku.generator import (
    EMPTY,
    SIZE,
    create_empty_board,
    deep_copy,
    fill_board,
    generate_full_grid,
    generate_puzzle,
    is_safe,
    remove_cells,
)
from sudoku.solver import count_solutions, solve, solve_board
from sudoku.validator import (
    find_conflicts,
    has_conflict,
    is_complete,
    is_completed,
    is_valid_board,
    is_valid_sudoku,
)
