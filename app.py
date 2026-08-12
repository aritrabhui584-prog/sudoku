import random
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

def is_valid(board, r, c, val):
    # Check row and column
    for idx in range(4):
        if board[r][idx] == val or board[idx][c] == val:
            return False
    # Check 2x2 box
    box_r, box_c = (r // 2) * 2, (c // 2) * 2
    for i in range(2):
        for j in range(2):
            if board[box_r + i][box_c + j] == val:
                return False
    return True

def fill_board(board):
    for r in range(4):
        for c in range(4):
            if board[r][c] == 0:
                nums = [1, 2, 3, 4]
                random.shuffle(nums)
                for val in nums:
                    if is_valid(board, r, c, val):
                        board[r][c] = val
                        if fill_board(board):
                            return True
                        board[r][c] = 0
                return False
    return True

def make_puzzle(solved_board):
    puzzle = [row[:] for row in solved_board]
    cells = [(r, c) for r in range(4) for c in range(4)]
    random.shuffle(cells)
    
    # Remove 9 numbers for a good mini sudoku challenge
    for i in range(9):
        r, c = cells[i]
        puzzle[r][c] = 0
    return puzzle

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/new', methods=['GET'])
def get_new_puzzle():
    board = [[0]*4 for _ in range(4)]
    fill_board(board)
    puzzle = make_puzzle(board)
    return jsonify({
        'puzzle': puzzle
    })

@app.route('/api/check', methods=['POST'])
def check_puzzle():
    data = request.get_json()
    if not data or 'grid' not in data:
        return jsonify({'error': 'Invalid request data'}), 400
        
    grid = data['grid']
    
    # Check dimensions
    if len(grid) != 4 or any(len(row) != 4 for row in grid):
        return jsonify({'valid': False, 'message': 'Invalid board size.'})
        
    # Check if fully filled with digits 1-4
    for r in range(4):
        for c in range(4):
            try:
                val = int(grid[r][c])
                if val not in [1, 2, 3, 4]:
                    return jsonify({'valid': False, 'message': 'Board is incomplete or contains invalid numbers.'})
            except (ValueError, TypeError):
                return jsonify({'valid': False, 'message': 'Board is incomplete or contains invalid characters.'})

    # Validate rows, columns, and 2x2 boxes
    for r in range(4):
        row_vals = [grid[r][c] for c in range(4)]
        if len(set(row_vals)) != 4:
            return jsonify({'valid': False, 'message': 'Duplicate values found.'})
            
    for c in range(4):
        col_vals = [grid[r][c] for r in range(4)]
        if len(set(col_vals)) != 4:
            return jsonify({'valid': False, 'message': 'Duplicate values found.'})
            
    for box_r in [0, 2]:
        for box_c in [0, 2]:
            box_vals = []
            for r in range(2):
                for c in range(2):
                    box_vals.append(grid[box_r + r][box_c + c])
            if len(set(box_vals)) != 4:
                return jsonify({'valid': False, 'message': 'Duplicate values found.'})

    return jsonify({'valid': True, 'message': 'Congratulations! You solved it!'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
