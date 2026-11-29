# Copilot Instructions: Flask Sudoku

## Project
Refactor a legacy Flask Sudoku app into a modular, modern app with difficulty
levels, timer, hints, checking, dark mode, and a Top 10 scoreboard.

## Python
- Python 3.10+, type hints on all functions, docstrings on public functions.
- Follow PEP 8. Keep functions small, single-purpose, and testable.
- Put game logic in a `sudoku/` package (generator, solver, validator).
- Keep Flask routes thin: parse input, call logic, return JSON.

## Flask
- JSON API under `/api/...`.
- Return consistent errors: `{"error": "message"}` with proper status codes.
- Validate all input (difficulty, board shape, values 0-9).

## Puzzles
- Every puzzle must have exactly one solution (use a solution counter).
- Difficulty controls the number of prefilled cells: easy > medium > hard.

## Frontend
- Plain CSS with CSS variables for light/dark themes. No inline styles.
- Alternate colors on 3x3 boxes. Responsive from mobile to desktop.
- Vanilla JS in modules, no unnecessary libraries.
- Keep text and buttons readable (WCAG AA contrast) in both themes.

## Testing
- Use pytest. Add or update tests for every feature.
- Run tests after each refactor.

## Style
- Add brief comments explaining non-obvious decisions.
- Prefer clear names over clever code.