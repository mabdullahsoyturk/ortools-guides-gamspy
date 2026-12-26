"""All standard Young tableaux of size 5 with their partitions (young_tableaux.py).

The cells of a 5x5 grid hold 1 to 5 once each and 6 elsewhere (an empty cell), and do not decrease along rows and
columns.
"""

import _b_solutions
import gamspy as gp

N = 5


def solve():
    m = gp.Container()
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, N + 1)], description="rows")
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(1, N + 1)], description="columns")
    v = gp.Set(m, "v", records=range(1, N + 2), description="values, the last one is an empty cell")
    is_value = gp.Variable(m, "is_value", type="binary", domain=[r, c, v])
    x = gp.Variable(m, "x", domain=[r, c], description="value of a cell")
    p = gp.Variable(m, "p", domain=r, description="cells used in row r, the partition")
    is_value.lo["r1", "c1", "1"] = 1

    one_value = gp.Equation(m, "one_value", domain=[r, c])
    one_value[r, c] = gp.Sum(v, is_value[r, c, v]) == 1
    value = gp.Equation(m, "value", domain=[r, c])
    value[r, c] = x[r, c] == gp.Sum(v, v.val * is_value[r, c, v])
    once = gp.Equation(m, "once", domain=v)
    once[v].where[v.val <= N] = gp.Sum((r, c), is_value[r, c, v]) == 1
    along_row = gp.Equation(m, "along_row", domain=[r, c])
    along_row[r, c].where[gp.Ord(c) > 1] = x[r, c] >= x[r, c.lag(1)]
    along_column = gp.Equation(m, "along_column", domain=[r, c])
    along_column[r, c].where[gp.Ord(r) > 1] = x[r, c] >= x[r.lag(1), c]
    row_size = gp.Equation(m, "row_size", domain=r)
    row_size[r] = p[r] == gp.Sum((c, v), is_value[r, c, v].where[v.val <= N])
    size = gp.Equation(m, "size")
    size[...] = gp.Sum(r, p[r]) == N
    partition = gp.Equation(m, "partition", domain=r)
    partition[r].where[gp.Ord(r) > 1] = p[r.lag(1)] >= p[r]

    equations = [one_value, value, once, along_row, along_column, row_size, size, partition]
    model = gp.Model(m, "young", equations=equations, problem="MIP", sense="feasibility")
    grids = _b_solutions.grids(model, is_value, N, N)
    tableaux = [[[x for x in row if x <= N] for row in grid if row[0] <= N] for grid in grids]
    return {"n_solutions": len(tableaux), "tableaux": sorted(tableaux)}


if __name__ == "__main__":
    print(solve())
