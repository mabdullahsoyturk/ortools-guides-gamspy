"""Futoshiki: two latin squares with inequalities between neighbouring cells (futoshiki.py)."""

import _b_latin
import _b_solutions
import gamspy as gp

PUZZLES = {  # size, given cells (row, column, value), and pairs of cells (r1, c1, r2, c2) with cell 1 < cell 2
    "puzzle_1": (
        5,
        [(1, 3, 3), (1, 4, 2)],
        [
            (1, 2, 1, 1),
            (1, 4, 1, 5),
            (2, 3, 1, 3),
            (3, 3, 2, 3),
            (3, 4, 2, 4),
            (2, 5, 3, 5),
            (3, 2, 4, 2),
            (4, 4, 4, 3),
            (5, 2, 5, 1),
            (5, 4, 5, 3),
            (5, 5, 4, 5),
        ],
    ),
    "puzzle_2": (
        5,
        [(2, 1, 4), (2, 5, 2), (3, 3, 4), (4, 5, 4)],
        [(1, 2, 1, 1), (1, 4, 1, 3), (1, 5, 1, 4), (4, 4, 4, 5), (5, 1, 5, 2), (5, 2, 5, 3)],
    ),
}


def solve_puzzle(size, given, less):
    m = gp.Container()
    r, c, v, is_value, equations = _b_latin.build(m, size, given)
    i, j = gp.Alias(m, "i", r), gp.Alias(m, "j", c)
    pairs = [(f"r{a}", f"c{b}", f"r{d}", f"c{e}") for a, b, d, e in less]
    smaller = gp.Set(m, "smaller", domain=[r, c, r, c], records=pairs)
    increase = gp.Equation(m, "increase", domain=[r, c, r, c])
    increase[smaller[r, c, i, j]] = gp.Sum(v, v.val * is_value[r, c, v]) + 1 <= gp.Sum(v, v.val * is_value[i, j, v])
    model = gp.Model(m, "futoshiki", equations=[*equations, increase], problem="MIP", sense="feasibility")
    solutions = _b_solutions.grids(model, is_value, size, size)
    return {"n_solutions": len(solutions), "grids": solutions}


def solve():
    return {name: solve_puzzle(*puzzle) for name, puzzle in PUZZLES.items()}


if __name__ == "__main__":
    print(solve())
