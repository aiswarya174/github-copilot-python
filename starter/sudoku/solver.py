"""Sudoku solving and solution counting."""

from typing import Optional

from .validator import has_conflict

SIZE = 9
EMPTY = 0
Board = list[list[int]]


def _validate_board(board: Board) -> None:
    if len(board) != SIZE or any(len(row) != SIZE for row in board):
        raise ValueError("Board must be a 9x9 grid")
    if any(
        not isinstance(value, int) or not 0 <= value <= SIZE
        for row in board
        for value in row
    ):
        raise ValueError("Board values must be integers between 0 and 9")
    if has_conflict(board):
        raise ValueError("Board contains conflicting values")


def solve(board: Board) -> Optional[Board]:
    """Return one solved copy of board, or None if board is unsolvable."""
    from copy import deepcopy

    working = deepcopy(board)
    _validate_board(working)

    def backtrack() -> bool:
        for row in range(SIZE):
            for col in range(SIZE):
                if working[row][col] != EMPTY:
                    continue
                for candidate in range(1, SIZE + 1):
                    if _candidate_is_safe(working, row, col, candidate):
                        working[row][col] = candidate
                        if backtrack():
                            return True
                        working[row][col] = EMPTY
                return False
        return True

    return working if backtrack() else None


def solve_board(board: Board) -> Optional[Board]:
    """Backward-compatible descriptive alias for solve."""
    return solve(board)


def solve_sudoku(board: Board) -> Optional[Board]:
    """Alias for solve."""
    return solve(board)


def _candidate_is_safe(board: Board, row: int, col: int, candidate: int) -> bool:
    for index in range(SIZE):
        if board[row][index] == candidate or board[index][col] == candidate:
            return False
    start_row = row - row % 3
    start_col = col - col % 3
    for box_row in range(start_row, start_row + 3):
        for box_col in range(start_col, start_col + 3):
            if board[box_row][box_col] == candidate:
                return False
    return True


def count_solutions(board: Board, limit: int = 2) -> int:
    """Count solutions for board, stopping once limit is reached."""
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("limit must be a positive integer")

    from copy import deepcopy

    working = deepcopy(board)
    _validate_board(working)
    count = 0

    def backtrack() -> None:
        nonlocal count
        if count >= limit:
            return

        selected: Optional[tuple[int, int, list[int]]] = None
        for row in range(SIZE):
            for col in range(SIZE):
                if working[row][col] == EMPTY:
                    candidates = [
                        candidate
                        for candidate in range(1, SIZE + 1)
                        if _candidate_is_safe(working, row, col, candidate)
                    ]
                    if not candidates:
                        return
                    if selected is None or len(candidates) < len(selected[2]):
                        selected = (row, col, candidates)
                        if len(candidates) == 1:
                            break
            if selected is not None and len(selected[2]) == 1:
                break

        if selected is None:
            count += 1
            return

        row, col, candidates = selected
        for candidate in candidates:
            working[row][col] = candidate
            backtrack()
            working[row][col] = EMPTY
            if count >= limit:
                return

    backtrack()
    return count
