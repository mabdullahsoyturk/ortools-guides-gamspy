"""Complete a partly filled latin square of order 5 (quasigroup_completion.py)."""

import _b_latin
import _b_solutions
import gamspy as gp

PUZZLE = [[1, 0, 0, 0, 4], [0, 5, 0, 0, 0], [4, 0, 0, 2, 0], [0, 4, 0, 0, 0], [0, 0, 5, 0, 1]]


def solve():
    size = len(PUZZLE)
    m = gp.Container()
    _, _, _, is_value, equations = _b_latin.build(m, size, _b_latin.given_cells(PUZZLE))
    model = gp.Model(m, "quasigroup", equations=equations, problem="MIP", sense="feasibility")
    solutions = _b_solutions.grids(model, is_value, size, size)
    return {"n_solutions": len(solutions), "grids": solutions}


if __name__ == "__main__":
    print(solve())
