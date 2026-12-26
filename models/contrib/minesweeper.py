"""Minesweeper: find the mines from the number of mines around each open cell (minesweeper.py)."""

import _b_neighbours

CLUES = [
    "23.22.21",
    "..4..4.2",
    "......4.",
    ".5.6...2",
    "2...55.2",
    "134...4.",
    "01.4...3",
    "012.23.2",
]


def solve():
    return _b_neighbours.solve(CLUES, clue_cells_are_white=True)


if __name__ == "__main__":
    print(solve())
