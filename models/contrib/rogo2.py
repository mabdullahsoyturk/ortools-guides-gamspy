"""Rogo: closed walk of 12 steps on a grid that collects the most points (rogo2.py).

Upstream assigns coordinates to the steps. Here the walk is a loop in the grid graph without the forbidden cell: every
cell has degree 0 or 2, 12 cells are visited, and solutions with several loops are cut off.
"""

import _b_loop
import gamspy as gp

STEPS = 12
POINTS = ["2........", ".3..1..2.", "......#.2", "..2#.....", "....2..1."]  # # is a forbidden cell


def solve():
    points = {(i, j): x for i, row in enumerate(POINTS) for j, x in enumerate(row) if x != "#"}
    m = gp.Container()
    loop = _b_loop.Loop(m, points)
    n = loop.n
    worth = gp.Parameter(m, "worth", domain=n)
    worth.setRecords([(name, int(points[cell])) for name, cell in loop.names.items() if points[cell] != "."])
    length = gp.Equation(m, "length")
    length[...] = gp.Sum(n, loop.visit[n]) == STEPS
    model, edges = loop.solve([length], sense="max", objective=gp.Sum(n, worth[n] * loop.visit[n]))
    return {"objective": model.objective_value, "n_steps": len(edges), "edges": edges}


if __name__ == "__main__":
    print(solve())
