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
    if not 0 <= clues <= SIZE * SIZE:
        raise ValueError("Clues must be between 0 and 81")
    if len(board) != SIZE or any(len(row) != SIZE for row in board):
        raise ValueError("Board must be a 9x9 grid")

    attempts = SIZE * SIZE - clues
    while attempts > 0:
        row = random.randrange(SIZE)
        col = random.randrange(SIZE)
        if board[row][col] != EMPTY:
            board[row][col] = EMPTY
            attempts -= 1


UNIQUE_17_PUZZLE = (
    "000000010"
    "400000000"
    "020000000"
    "000050407"
    "008000300"
    "001090000"
    "300400200"
    "050100000"
    "000806000"
)
UNIQUE_17_SOLUTION = (
    "693784512"
    "486512937"
    "257963184"
    "568241379"
    "912657348"
    "374198625"
    "845326791"
    "739845126"
    "126479853"
)


def _transformed_unique_puzzle(target_clues: int) -> tuple[Board, Board]:
    """Build an equivalent uniquely solvable puzzle at a target clue count."""
    if len(UNIQUE_17_PUZZLE) != SIZE * SIZE:
        raise RuntimeError("The unique puzzle pattern is invalid")

    bands = [0, 1, 2]
    random.shuffle(bands)
    rows = []
    for band in bands:
        band_rows = [band * 3, band * 3 + 1, band * 3 + 2]
        random.shuffle(band_rows)
        rows.extend(band_rows)

    stacks = [0, 1, 2]
    random.shuffle(stacks)
    cols = []
    for stack in stacks:
        stack_cols = [stack * 3, stack * 3 + 1, stack * 3 + 2]
        random.shuffle(stack_cols)
        cols.extend(stack_cols)

    symbols = list(range(1, SIZE + 1))
    random.shuffle(symbols)
    symbol_map = {
        value: symbols[value - 1]
        for value in range(1, SIZE + 1)
    }

    solution = create_empty_board()
    for source_row in range(SIZE):
        for source_col in range(SIZE):
            source_value = int(UNIQUE_17_SOLUTION[
                source_row * SIZE + source_col
            ])
            solution[rows[source_row]][cols[source_col]] = symbol_map[
                source_value
            ]

    clue_positions = {
        (rows[row], cols[col])
        for row in range(SIZE)
        for col in range(SIZE)
        if UNIQUE_17_PUZZLE[row * SIZE + col] != "0"
    }
    extra_positions = [
        (row, col)
        for row in range(SIZE)
        for col in range(SIZE)
        if (row, col) not in clue_positions
    ]
    random.shuffle(extra_positions)
    clue_positions.update(extra_positions[:target_clues - len(clue_positions)])

    puzzle = create_empty_board()
    for row, col in clue_positions:
        puzzle[row][col] = solution[row][col]

    return puzzle, solution


def generate_puzzle(
    difficulty: str | int = "medium",
    clues: Optional[int] = None,
) -> tuple[Board, Board]:
    """Create a puzzle and its matching solution."""
    if isinstance(difficulty, int) and clues is None:
        clues = difficulty
        difficulty = "medium"

    if isinstance(difficulty, str):
        difficulty_targets = {"easy": 40, "medium": 32, "hard": 26}
        if difficulty not in difficulty_targets:
            raise ValueError(
                "Unknown difficulty; choose 'easy', 'medium', or 'hard'"
            )
    elif not isinstance(difficulty, str):
        raise ValueError("Unknown difficulty")

    if clues is not None:
        if not isinstance(clues, int) or isinstance(clues, bool):
            raise TypeError("Clues must be an integer")
        if not 0 <= clues <= SIZE * SIZE:
            raise ValueError("Clues must be between 0 and 81")

        board = create_empty_board()
        fill_board(board)
        solution = deep_copy(board)
        remove_cells(board, clues)
        return deep_copy(board), solution

    from .solver import count_solutions

    target_clues = difficulty_targets[difficulty]
    for _attempt in range(20):
        solution = generate_full_grid()
        puzzle = deep_copy(solution)
        remaining_clues = SIZE * SIZE

        while remaining_clues > target_clues:
            positions = [
                (row, col)
                for row in range(SIZE)
                for col in range(SIZE)
                if puzzle[row][col] != EMPTY
            ]
            random.shuffle(positions)
            removals_this_pass = 0

            for row, col in positions:
                if remaining_clues <= target_clues:
                    break
                saved = puzzle[row][col]
                puzzle[row][col] = EMPTY
                if count_solutions(puzzle, limit=2) == 1:
                    remaining_clues -= 1
                    removals_this_pass += 1
                else:
                    puzzle[row][col] = saved

            if removals_this_pass == 0:
                break

        if remaining_clues == target_clues:
            return puzzle, solution

    puzzle, solution = _transformed_unique_puzzle(target_clues)
    if count_solutions(puzzle, limit=2) == 1:
        return puzzle, solution

    raise RuntimeError(
        f"Could not generate a unique {difficulty} puzzle with "
        f"{target_clues} clues"
    )
