"""Survo puzzle: fill a 3x4 table with the numbers 1 to 12 for given row and column sums (survo_puzzle.py)."""

import _b_solutions
import gamspy as gp

ROW_SUMS = [30, 18, 30]
COLUMN_SUMS = [27, 16, 10, 25]
GIVEN = [(1, 2, 6), (2, 1, 8), (3, 3, 3)]


def solve():
    rows, columns = len(ROW_SUMS), len(COLUMN_SUMS)
    m = gp.Container()
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, rows + 1)], description="rows")
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(1, columns + 1)], description="columns")
    v = gp.Set(m, "v", records=range(1, rows * columns + 1), description="numbers")
    row_sum = gp.Parameter(m, "row_sum", domain=r, records=[(f"r{k}", x) for k, x in enumerate(ROW_SUMS, 1)])
    column_sum = gp.Parameter(m, "column_sum", domain=c, records=[(f"c{k}", x) for k, x in enumerate(COLUMN_SUMS, 1)])
    is_value = gp.Variable(m, "is_value", type="binary", domain=[r, c, v], description="cell has number v")
    for i, j, x in GIVEN:
        is_value.lo[f"r{i}", f"c{j}", str(x)] = 1
    one_value = gp.Equation(m, "one_value", domain=[r, c])
    one_value[r, c] = gp.Sum(v, is_value[r, c, v]) == 1
    one_cell = gp.Equation(m, "one_cell", domain=v)
    one_cell[v] = gp.Sum((r, c), is_value[r, c, v]) == 1
    row_total = gp.Equation(m, "row_total", domain=r)
    row_total[r] = gp.Sum((c, v), v.val * is_value[r, c, v]) == row_sum[r]
    column_total = gp.Equation(m, "column_total", domain=c)
    column_total[c] = gp.Sum((r, v), v.val * is_value[r, c, v]) == column_sum[c]
    equations = [one_value, one_cell, row_total, column_total]
    model = gp.Model(m, "survo", equations=equations, problem="MIP", sense="feasibility")
    solutions = _b_solutions.grids(model, is_value, rows, columns)
    return {"n_solutions": len(solutions), "grids": solutions}


if __name__ == "__main__":
    print(solve())
