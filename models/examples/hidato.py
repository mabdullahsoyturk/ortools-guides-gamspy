"""Six Hidato puzzles: consecutive numbers are in adjacent cells (hidato_sat.py)."""

import _path

PUZZLES = [
    [[6, 0, 9], [0, 2, 8], [1, 0, 0]],
    [
        [0, 44, 41, 0, 0, 0, 0],
        [0, 43, 0, 28, 29, 0, 0],
        [0, 1, 0, 0, 0, 33, 0],
        [0, 2, 25, 4, 34, 0, 36],
        [49, 16, 0, 23, 0, 0, 0],
        [0, 19, 0, 0, 12, 7, 0],
        [0, 0, 0, 14, 0, 0, 0],
    ],
    [[0, 0, 20, 0, 0], [0, 0, 0, 16, 18], [22, 0, 15, 0, 0], [23, 0, 1, 14, 11], [0, 25, 0, 0, 12]],
    [[0, 0, 0, 0, 14], [0, 18, 12, 0, 0], [0, 0, 17, 4, 5], [0, 0, 7, 0, 0], [9, 8, 25, 1, 0]],
    [
        [0, 26, 0, 0, 0, 18],
        [0, 0, 27, 0, 0, 19],
        [31, 23, 0, 0, 14, 0],
        [0, 33, 8, 0, 15, 1],
        [0, 0, 0, 5, 0, 0],
        [35, 36, 0, 10, 0, 0],
    ],
    [
        [64, 0, 0, 0, 0, 0, 0, 0],
        [1, 63, 0, 59, 15, 57, 53, 0],
        [0, 4, 0, 14, 0, 0, 0, 0],
        [3, 0, 11, 0, 20, 19, 0, 50],
        [0, 0, 0, 0, 22, 0, 48, 40],
        [9, 0, 0, 32, 23, 0, 0, 41],
        [27, 0, 0, 0, 36, 0, 46, 0],
        [28, 30, 0, 35, 0, 0, 0, 0],
    ],
]


def solve_puzzle(puzzle):
    size = len(puzzle)
    cells = [(r, c) for r in range(size) for c in range(size)]
    steps = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    near = [(size * r + c, size * (r + a) + c + b) for r, c in cells for a, b in steps if (r + a, c + b) in cells]
    given = {size * r + c: puzzle[r][c] - 1 for r, c in cells if puzzle[r][c]}
    solution = [[0] * size for _ in range(size)]
    for number, cell in enumerate(_path.solve(len(cells), near, given), start=1):
        solution[cell // size][cell % size] = number
    return solution


def solve():
    return {f"puzzle_{k}": solve_puzzle(puzzle) for k, puzzle in enumerate(PUZZLES, start=1)}


if __name__ == "__main__":
    print(solve())
