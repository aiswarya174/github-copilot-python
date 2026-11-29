from flask import Flask, jsonify, render_template, request

from sudoku.generator import generate_puzzle
from sudoku.validator import is_valid_board

app = Flask(__name__)

# Keep a simple in-memory store for current puzzle and solution
CURRENT = {
    'puzzle': None,
    'solution': None
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/new')
def new_game():
    clues_text = request.args.get('clues', '35')
    try:
        clues = int(clues_text)
    except (TypeError, ValueError):
        return jsonify({'error': 'Clues must be an integer'}), 400
    if not 17 <= clues <= 81:
        return jsonify({'error': 'Clues must be between 17 and 81'}), 400
    puzzle, solution = generate_puzzle(clues)
    CURRENT['puzzle'] = puzzle
    CURRENT['solution'] = solution
    return jsonify({'puzzle': puzzle})

@app.route('/check', methods=['POST'])
def check_solution():
    data = request.json
    board = data.get('board') if isinstance(data, dict) else None
    solution = CURRENT.get('solution')
    if solution is None:
        return jsonify({'error': 'No game in progress'}), 400
    if not is_valid_board(board):
        return jsonify({'error': 'Invalid board'}), 400
    incorrect = []
    for i in range(9):
        for j in range(9):
            if board[i][j] != solution[i][j]:
                incorrect.append([i, j])
    return jsonify({'incorrect': incorrect})

if __name__ == '__main__':
    app.run(debug=True)