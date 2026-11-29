import random
import pytest

import sudoku_logic
from sudoku.generator import generate_puzzle
from sudoku.solver import count_solutions


def count_clues(board):
    return sum(value != sudoku_logic.EMPTY for row in board for value in row)


def is_valid_sudoku(board):
    expected = set(range(1, sudoku_logic.SIZE + 1))
    if len(board) != sudoku_logic.SIZE:
        return False
    if any(len(row) != sudoku_logic.SIZE for row in board):
        return False
    if any(set(row) != expected for row in board):
        return False
    if any({board[row][col] for row in range(sudoku_logic.SIZE)} != expected for col in range(sudoku_logic.SIZE)):
        return False
    for box_row in range(0, sudoku_logic.SIZE, 3):
        for box_col in range(0, sudoku_logic.SIZE, 3):
            values = {
                board[row][col]
                for row in range(box_row, box_row + 3)
                for col in range(box_col, box_col + 3)
            }
            if values != expected:
                return False
    return True


def test_create_empty_board():
    board = sudoku_logic.create_empty_board()

    assert len(board) == sudoku_logic.SIZE
    assert all(len(row) == sudoku_logic.SIZE for row in board)
    assert all(value == sudoku_logic.EMPTY for row in board for value in row)


def test_deep_copy_is_independent():
    original = [[1, 2], [3, 4]]

    copied = sudoku_logic.deep_copy(original)
    copied[0][0] = 9

    assert original == [[1, 2], [3, 4]]


def test_is_safe_rejects_row_column_and_box_conflicts():
    board = sudoku_logic.create_empty_board()
    board[0][0] = 5
    board[1][4] = 5
    board[4][1] = 5

    assert not sudoku_logic.is_safe(board, 0, 8, 5)
    assert not sudoku_logic.is_safe(board, 8, 0, 5)
    assert not sudoku_logic.is_safe(board, 1, 1, 5)
    assert sudoku_logic.is_safe(board, 8, 8, 5)


def test_fill_board_creates_valid_complete_grid():
    board = sudoku_logic.create_empty_board()

    assert sudoku_logic.fill_board(board)
    assert is_valid_sudoku(board)


def test_remove_cells_removes_requested_number(monkeypatch):
    board = sudoku_logic.create_empty_board()
    sudoku_logic.fill_board(board)
    positions = [(row, col) for row in range(9) for col in range(9)]
    position_iterator = iter(positions)
    call_index = 0
    position = None

    def sequential_randrange(limit):
        nonlocal call_index, position
        if call_index % 2 == 0:
            position = next(position_iterator)
            value = position[0]
        else:
            value = position[1]
        call_index += 1
        return value

    monkeypatch.setattr(random, "randrange", sequential_randrange)
    sudoku_logic.remove_cells(board, clues=35)

    assert count_clues(board) == 35


def test_generate_puzzle_matches_solution(monkeypatch):
    positions = [(row, col) for row in range(9) for col in range(9)]
    position_iterator = iter(positions)
    call_index = 0
    position = None

    def sequential_randrange(limit):
        nonlocal call_index, position
        if call_index % 2 == 0:
            position = next(position_iterator)
            value = position[0]
        else:
            value = position[1]
        call_index += 1
        return value

    monkeypatch.setattr(random, "randrange", sequential_randrange)

    puzzle, solution = sudoku_logic.generate_puzzle(clues=35)

    assert count_clues(puzzle) == 35
    assert is_valid_sudoku(solution)
    assert all(
        puzzle[row][col] == sudoku_logic.EMPTY
        or puzzle[row][col] == solution[row][col]
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
    )


@pytest.mark.parametrize(
    ("difficulty", "target_clues"),
    [("easy", 40), ("medium", 32), ("hard", 26)],
)
def test_generate_puzzle_difficulty(difficulty, target_clues):
    puzzle, _solution = generate_puzzle(difficulty=difficulty)

    assert sum(value != 0 for row in puzzle for value in row) == target_clues
    assert count_solutions(puzzle, limit=2) == 1


def test_generate_puzzle_rejects_unknown_difficulty():
    with pytest.raises(ValueError, match="Unknown difficulty"):
        generate_puzzle(difficulty="expert")
