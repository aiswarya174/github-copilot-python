"""Sudoku board validation helpers."""

SIZE = 9
EMPTY = 0
Board = list[list[int]]


def _validate_shape_and_values(board: Board) -> None:
    if len(board) != SIZE or any(len(row) != SIZE for row in board):
        raise ValueError("Board must be a 9x9 grid")
    if any(
        not isinstance(value, int) or not 0 <= value <= SIZE
        for row in board
        for value in row
    ):
        raise ValueError("Board values must be integers between 0 and 9")


def find_conflicts(board: Board) -> list[tuple[int, int]]:
    """Return coordinates of cells that participate in a conflict."""
    _validate_shape_and_values(board)
    conflicts: set[tuple[int, int]] = set()

    for row in range(SIZE):
        for col in range(SIZE):
            value = board[row][col]
            if value == EMPTY:
                continue
            for other_col in range(SIZE):
                if other_col != col and board[row][other_col] == value:
                    conflicts.update(((row, col), (row, other_col)))
            for other_row in range(SIZE):
                if other_row != row and board[other_row][col] == value:
                    conflicts.update(((row, col), (other_row, col)))

    for box_row in range(0, SIZE, 3):
        for box_col in range(0, SIZE, 3):
            seen: dict[int, list[tuple[int, int]]] = {}
            for row in range(box_row, box_row + 3):
                for col in range(box_col, box_col + 3):
                    value = board[row][col]
                    if value != EMPTY:
                        seen.setdefault(value, []).append((row, col))
            for coordinates in seen.values():
                if len(coordinates) > 1:
                    conflicts.update(coordinates)

    return sorted(conflicts)


def has_conflict(board: Board) -> bool:
    """Return whether board contains any duplicate value conflicts."""
    return bool(find_conflicts(board))


def is_complete(board: Board) -> bool:
    """Return whether board is full and contains no conflicts."""
    _validate_shape_and_values(board)
    return all(value != EMPTY for row in board for value in row) and not has_conflict(board)


def is_completed(board: Board) -> bool:
    """Alias for is_complete."""
    return is_complete(board)


def is_valid_board(board: Board) -> bool:
    """Return whether board is structurally valid and conflict-free."""
    try:
        _validate_shape_and_values(board)
    except (TypeError, ValueError):
        return False
    return not has_conflict(board)


def is_valid_sudoku(board: Board) -> bool:
    """Return whether a completed board is a valid Sudoku solution."""
    if not isinstance(board, list):
        return False
    try:
        complete = is_complete(board)
    except (TypeError, ValueError):
        return False
    if not complete:
        return False
    expected = set(range(1, SIZE + 1))
    return all(set(row) == expected for row in board)
