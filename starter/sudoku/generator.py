"""Generation of complete Sudoku grids and puzzles."""

import copy
import random
from typing import Optional

SIZE = 9
EMPTY = 0
Board = list[list[int]]


def deep_copy(board: Board) -> Board:
    """Return an independent copy of a Sudoku board."""
    return copy.deepcopy(board)


def create_empty_board() -> Board:
    """Create a 9x9 board filled with empty cells."""
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]


def generate_full_grid(board: Optional[Board] = None) -> Board:
    """Generate and return a filled, valid Sudoku grid."""
    grid = create_empty_board() if board is None else deep_copy(board)
    if not fill_board(grid):
        raise RuntimeError("Could not generate a complete Sudoku grid")
    return grid


def is_safe(board: Board, row: int, col: int, num: int) -> bool:
    """Return whether num may be placed at board[row][col]."""
    if not 0 <= row < SIZE or not 0 <= col < SIZE:
        raise ValueError("Row and column must be between 0 and 8")
    if not 1 <= num <= SIZE:
        raise ValueError("Number must be between 1 and 9")

    for index in range(SIZE):
        if board[row][index] == num or board[index][col] == num:
            return False

    start_row = row - row % 3
    start_col = col - col % 3
    for box_row in range(start_row, start_row + 3):
        for box_col in range(start_col, start_col + 3):
            if board[box_row][box_col] == num:
                return False
    return True


def fill_board(board: Board) -> bool:
    """Fill an empty or partially empty board with a valid solution."""
    if len(board) != SIZE or any(len(row) != SIZE for row in board):
        raise ValueError("Board must be a 9x9 grid")
    if any(
        not isinstance(value, int) or not 0 <= value <= SIZE
        for row in board
        for value in row
    ):
        raise ValueError("Board values must be integers between 0 and 9")

    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                candidates = list(range(1, SIZE + 1))
                random.shuffle(candidates)
                for candidate in candidates:
                    if is_safe(board, row, col, candidate):
                        board[row][col] = candidate
                        if fill_board(board):
                            return True
                        board[row][col] = EMPTY
                return False
    return True


def remove_cells(board: Board, clues: int) -> None:
    """Remove cells from board until exactly clues cells remain."""
    if not isinstance(clues, int) or isinstance(clues, bool):
        raise TypeError("Clues must be an integer")
    if not 17 <= clues <= SIZE * SIZE:
        raise ValueError("Clues must be between 17 and 81")
    if len(board) != SIZE or any(len(row) != SIZE for row in board):
        raise ValueError("Board must be a 9x9 grid")

    attempts = SIZE * SIZE - clues
    while attempts > 0:
        row = random.randrange(SIZE)
        col = random.randrange(SIZE)
        if board[row][col] != EMPTY:
            board[row][col] = EMPTY
            attempts -= 1


def generate_puzzle(clues: int = 35) -> tuple[Board, Board]:
    """Create a puzzle and its matching solution with a unique answer."""
    if not isinstance(clues, int) or isinstance(clues, bool):
        raise TypeError("Clues must be an integer")
    if not 17 <= clues <= SIZE * SIZE:
        raise ValueError("Clues must be between 17 and 81")

    solution = generate_full_grid()
    puzzle = deep_copy(solution)

    positions = [(row, col) for row in range(SIZE) for col in range(SIZE)]
    random.shuffle(positions)
    remaining_clues = SIZE * SIZE

    from .solver import count_solutions

    for row, col in positions:
        if remaining_clues <= clues:
            break
        saved = puzzle[row][col]
        puzzle[row][col] = EMPTY
        if count_solutions(puzzle, limit=2) == 1:
            remaining_clues -= 1
        else:
            puzzle[row][col] = saved

    return puzzle, solution
