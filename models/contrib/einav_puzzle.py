"""Flip the signs of rows and columns of a table: all sums nonnegative, least total (einav_puzzle.py, einav_puzzle2.py).

The two scripts have the same model. The product of a row sign and a column sign is written with binaries as 1 - 2 * w,
where w = 1 if exactly one of the two is flipped.
"""

import gamspy as gp

DATA = [
    [33, 30, 10, -6, 18, -7, -11, 23, -6],
    [16, -19, 9, -26, -8, -19, -8, -21, -14],
    [17, 12, -14, 31, -30, 13, -13, 19, 16],
    [-6, -11, 1, 17, -12, -4, -7, 14, -21],
    [18, -31, 34, -22, 17, -19, 20, 24, 6],
    [33, -18, 17, -15, 31, -5, 3, 27, -3],
    [-18, -20, -18, 31, 6, 4, -2, -12, 24],
    [27, 14, 4, -29, -3, 5, -29, 8, -12],
    [-15, -7, -23, 23, -9, -8, 6, 8, -12],
    [33, -23, -19, -4, -8, -7, 11, -12, 31],
    [-20, 19, -15, -30, 11, 32, 7, 14, -5],
    [-23, 18, -32, -2, -31, -7, 8, 24, 16],
    [32, -4, -10, -14, -6, -1, 0, 23, 23],
    [25, 0, -23, 22, 12, 28, -27, 15, 4],
    [-30, -13, -16, -3, -3, -32, -3, 27, -31],
    [22, 1, 26, 4, -2, -13, 26, 17, 14],
    [-9, -18, 3, -20, -27, -32, -11, 27, 13],
    [-17, 33, -7, 19, -32, 13, -31, -2, -24],
    [-31, 27, -31, -29, 15, 2, 29, -15, 33],
    [-18, -23, 15, 28, 0, 30, -4, 12, -32],
    [-3, 34, 27, -25, -18, 26, 1, 34, 26],
    [-21, -31, -10, -13, -30, -17, -12, -26, 31],
    [23, -31, -19, 21, -17, -10, 2, -23, 23],
    [-3, 6, 0, -3, -32, 0, -10, -25, 14],
    [-19, 9, 14, -27, 20, 15, -5, -27, 18],
    [11, -6, 24, 7, -17, 26, 20, -31, -25],
    [-25, 4, -16, 30, 33, 23, -4, -4, 23],
]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(len(DATA))], description="rows")
    j = gp.Set(m, "j", records=[f"j{k}" for k in range(len(DATA[0]))], description="columns")
    data = gp.Parameter(m, "data", domain=[i, j])
    data.setRecords([(f"i{r}", f"j{c}", value) for r, row in enumerate(DATA) for c, value in enumerate(row)])
    flip_row = gp.Variable(m, "flip_row", type="binary", domain=i)
    flip_column = gp.Variable(m, "flip_column", type="binary", domain=j)
    w = gp.Variable(m, "w", type="binary", domain=[i, j], description="the sign of entry (i, j) changes")

    either = gp.Equation(m, "either", domain=[i, j])
    either[i, j] = w[i, j] <= flip_row[i] + flip_column[j]
    not_both = gp.Equation(m, "not_both", domain=[i, j])
    not_both[i, j] = w[i, j] <= 2 - flip_row[i] - flip_column[j]
    only_row = gp.Equation(m, "only_row", domain=[i, j])
    only_row[i, j] = w[i, j] >= flip_row[i] - flip_column[j]
    only_column = gp.Equation(m, "only_column", domain=[i, j])
    only_column[i, j] = w[i, j] >= flip_column[j] - flip_row[i]
    x = data[i, j] * (1 - 2 * w[i, j])
    row_sums = gp.Equation(m, "row_sums", domain=i)
    row_sums[i] = gp.Sum(j, x) >= 0
    column_sums = gp.Equation(m, "column_sums", domain=j)
    column_sums[j] = gp.Sum(i, x) >= 0
    model = gp.Model(m, "einav", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum([i, j], x))
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, threads=4, time_limit=300))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
