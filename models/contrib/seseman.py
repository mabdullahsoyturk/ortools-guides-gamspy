"""Seseman convent: positive numbers on the border of a 3x3 grid, each side with sum 9 (seseman.py, seseman_b.py).

All solutions are listed; the total over the grid differs between them.
"""

import _b_solutions
import gamspy as gp

N = 3


def solve():
    side_sum = N * N
    border = [(i, j) for i in range(1, N + 1) for j in range(1, N + 1) if {i, j} & {1, N}]
    m = gp.Container()
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, N + 1)], description="rows")
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(1, N + 1)], description="columns")
    on_border = gp.Set(m, "on_border", domain=[r, c], records=[(f"r{i}", f"c{j}") for i, j in border])
    x = gp.Variable(m, "x", type="integer", domain=[r, c], description="number in a cell")
    x.up[r, c] = 0
    x.lo[on_border] = 1
    x.up[on_border] = side_sum
    total = gp.Variable(m, "total", type="integer", description="sum over the grid")
    total.lo[...] = 1
    total.up[...] = N**4
    rows = gp.Equation(m, "rows", domain=r)
    rows[r].where[(gp.Ord(r) == 1) | (gp.Ord(r) == N)] = gp.Sum(c, x[r, c]) == side_sum
    columns = gp.Equation(m, "columns", domain=c)
    columns[c].where[(gp.Ord(c) == 1) | (gp.Ord(c) == N)] = gp.Sum(r, x[r, c]) == side_sum
    total_sum = gp.Equation(m, "total_sum")
    total_sum[...] = total == gp.Sum((r, c), x[r, c])
    model = gp.Model(m, "seseman", equations=[rows, columns, total_sum], problem="MIP", sense="feasibility")
    grids, totals = [], []
    for levels, value in _b_solutions.enumerate_solutions(model, x, total):
        grids.append([int(levels.get((f"r{i}", f"c{j}"), 0)) for i in range(1, N + 1) for j in range(1, N + 1)])
        totals.append(int(value))
    assert totals == [sum(grid) for grid in grids]
    count = {str(value): totals.count(value) for value in sorted(set(totals))}
    return {"n_solutions": len(grids), "n_solutions_by_total": count, "grids": sorted(grids)}


if __name__ == "__main__":
    print(solve())
