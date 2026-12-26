"""All solutions of the 8-queens problem (nqueens_sat.py, examples/python/nqueens_sat.py, nqueens_cp.py).

The integer variables with all-different constraints become an assignment of rows to columns with at most one queen per
diagonal.
"""

import _pool
import gamspy as gp

SIZE = 8


def solve():
    cells = [(r, c) for r in range(SIZE) for c in range(SIZE)]
    m = gp.Container()
    r = gp.Set(m, "r", records=range(SIZE), description="rows")
    c = gp.Set(m, "c", records=range(SIZE), description="columns")
    d = gp.Set(
        m,
        "d",
        records=[f"sum{k}" for k in range(2 * SIZE - 1)] + [f"diff{k}" for k in range(1 - SIZE, SIZE)],
        description="diagonals",
    )
    on = gp.Set(
        m,
        "on",
        domain=[d, r, c],
        records=[(f"sum{i + j}", i, j) for i, j in cells] + [(f"diff{i - j}", i, j) for i, j in cells],
    )
    queen = gp.Variable(m, "queen", type="binary", domain=[r, c])
    per_row = gp.Equation(m, "per_row", domain=r)
    per_row[r] = gp.Sum(c, queen[r, c]) == 1
    per_column = gp.Equation(m, "per_column", domain=c)
    per_column[c] = gp.Sum(r, queen[r, c]) == 1
    per_diagonal = gp.Equation(m, "per_diagonal", domain=d)
    per_diagonal[d] = gp.Sum(on[d, r, c], queen[r, c]) <= 1

    model = gp.Model(m, "queens", equations=[per_row, per_column, per_diagonal], problem="MIP", sense="feasibility")
    boards = []
    for (levels,) in _pool.enumerate_solutions(model, queen):
        row = {int(j): i for i, j in levels}
        boards.append("".join(row[j] for j in range(SIZE)))
    return {"n_solutions": len(boards), "rows_by_column": sorted(boards)}


if __name__ == "__main__":
    print(solve())
