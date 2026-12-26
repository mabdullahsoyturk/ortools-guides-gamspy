"""Fill-a-Pix: each clue is the number of black cells in the 3x3 square around it (fill_a_pix.py)."""

import _b_neighbours

CLUES = [
    "........0.",
    ".88.2.0...",
    "5.8.......",
    ".....2...2",
    "1...456...",
    ".0...79..6",
    "...6..9..6",
    "..668787.5",
    ".4.666.6.4",
    "......3...",
]


def solve():
    return _b_neighbours.solve(CLUES, clue_cells_are_white=False)


if __name__ == "__main__":
    print(solve())
