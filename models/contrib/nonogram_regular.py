"""Nonogram: colour a grid so that the blocks in every row and column have the given lengths (nonogram_regular.py,
nonogram_table.py, nonogram_table2.py, nonogram_default_search.py).

The upstream scripts differ in the encoding of the regular constraint and in the search. Here every line is a unit flow
through the layered graph of its automaton, and the two lines through a cell read the same colour.
"""

import _b_automaton
import _b_solutions
import gamspy as gp

ROWS = [[2], [1, 2], [1, 1], [2], [1], [3], [3], [2, 2], [2, 1], [2, 2, 1], [2, 3], [2, 2]]
COLUMNS = [[2, 1], [1, 3], [2, 4], [3, 4], [4], [3], [3], [3], [2], [2]]


def solve():
    rows, columns = len(ROWS), len(COLUMNS)
    clues = {f"r{k}": clue for k, clue in enumerate(ROWS, 1)} | {f"c{k}": clue for k, clue in enumerate(COLUMNS, 1)}
    m = gp.Container()
    lengths = {line: columns if line[0] == "r" else rows for line in clues}
    line, t, one, equations = _b_automaton.build(
        m, {k: _b_automaton.blocks(clue) for k, clue in clues.items()}, lengths
    )
    r = gp.Set(m, "r", domain=line, records=[f"r{k}" for k in range(1, rows + 1)], description="rows")
    c = gp.Set(m, "c", domain=line, records=[f"c{k}" for k in range(1, columns + 1)], description="columns")
    row_step = gp.Set(m, "row_step", domain=[r, t], records=[(f"r{k}", f"t{k}") for k in range(1, rows + 1)])
    column_step = gp.Set(m, "column_step", domain=[c, t], records=[(f"c{k}", f"t{k}") for k in range(1, columns + 1)])
    filled = gp.Variable(m, "filled", type="binary", domain=[r, c], description="cell is coloured")
    in_row = gp.Equation(m, "in_row", domain=[r, c])
    in_row[r, c] = filled[r, c] == gp.Sum(column_step[c, t], one[r, t])
    in_column = gp.Equation(m, "in_column", domain=[r, c])
    in_column[r, c] = filled[r, c] == gp.Sum(row_step[r, t], one[c, t])

    model = gp.Model(m, "nonogram", equations=[*equations, in_row, in_column], problem="MIP", sense="feasibility")
    solutions = _b_solutions.pictures(model, filled, rows, columns)
    return {"n_solutions": len(solutions), "pictures": ["".join(" #"[x] for x in row) for row in solutions[0]]}


if __name__ == "__main__":
    result = solve()
    print(result["n_solutions"], *result["pictures"], sep="\n")
