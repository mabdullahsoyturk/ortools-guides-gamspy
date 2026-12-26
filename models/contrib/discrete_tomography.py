"""Recover a black and white picture from its row and column sums (discrete_tomography.py)."""

import _b_solutions
import gamspy as gp

ROW_SUMS = [0, 0, 8, 2, 6, 4, 5, 3, 7, 0, 0]
COLUMN_SUMS = [0, 0, 7, 1, 6, 3, 4, 5, 2, 7, 0, 0]


def solve():
    m = gp.Container()
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, len(ROW_SUMS) + 1)], description="rows")
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(1, len(COLUMN_SUMS) + 1)], description="columns")
    row_sum = gp.Parameter(m, "row_sum", domain=r, records=[(f"r{k}", x) for k, x in enumerate(ROW_SUMS, 1)])
    column_sum = gp.Parameter(m, "column_sum", domain=c, records=[(f"c{k}", x) for k, x in enumerate(COLUMN_SUMS, 1)])
    black = gp.Variable(m, "black", type="binary", domain=[r, c])
    rows = gp.Equation(m, "rows", domain=r)
    rows[r] = gp.Sum(c, black[r, c]) == row_sum[r]
    columns = gp.Equation(m, "columns", domain=c)
    columns[c] = gp.Sum(r, black[r, c]) == column_sum[c]
    model = gp.Model(m, "tomography", equations=[rows, columns], problem="MIP", sense="feasibility")
    solutions = _b_solutions.pictures(model, black, len(ROW_SUMS), len(COLUMN_SUMS))
    return {"n_solutions": len(solutions), "pictures": solutions}


if __name__ == "__main__":
    print(solve())
