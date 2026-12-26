"""Black and white grid in which some cells give the number of black cells in the 3x3 square around them."""

import _b_solutions
import gamspy as gp


def solve(clues, clue_cells_are_white):
    """All solutions for a list of strings with a digit or a dot per cell."""
    rows, columns = len(clues), len(clues[0])
    m = gp.Container()
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, rows + 1)], description="rows")
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(1, columns + 1)], description="columns")
    i, j = gp.Alias(m, "i", r), gp.Alias(m, "j", c)
    records = [(f"r{a}", f"c{b}", int(x)) for a, row in enumerate(clues, 1) for b, x in enumerate(row, 1) if x != "."]
    has_clue = gp.Set(m, "has_clue", domain=[r, c], records=[record[:2] for record in records])
    clue = gp.Parameter(m, "clue", domain=[r, c], records=records)
    black = gp.Variable(m, "black", type="binary", domain=[r, c])
    if clue_cells_are_white:
        black.up[has_clue[r, c]] = 0
    count = gp.Equation(m, "count", domain=[r, c])
    near = (gp.math.abs(gp.Ord(i) - gp.Ord(r)) <= 1) & (gp.math.abs(gp.Ord(j) - gp.Ord(c)) <= 1)
    count[has_clue[r, c]] = gp.Sum(gp.Domain(i, j).where[near], black[i, j]) == clue[r, c]
    model = gp.Model(m, "neighbours", equations=[count], problem="MIP", sense="feasibility")
    solutions = _b_solutions.pictures(model, black, rows, columns)
    return {"n_solutions": len(solutions), "pictures": solutions}
