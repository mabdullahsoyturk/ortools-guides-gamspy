"""Place c coins in every row and column of a grid, close to the diagonal (coins_grid.py, coins_grid_mip.py).

Both scripts have the same model: coins_grid.py uses n = 5 and c = 2, coins_grid_mip.py n = 31 and c = 14.
"""

import gamspy as gp


def place(n, c):
    m = gp.Container()
    i = gp.Set(m, "i", records=range(1, n + 1), description="rows and columns")
    j = gp.Alias(m, "j", i)
    x = gp.Variable(m, "x", type="binary", domain=[i, j], description="coin on field (i, j)")
    rows = gp.Equation(m, "rows", domain=i)
    rows[i] = gp.Sum(j, x[i, j]) == c
    columns = gp.Equation(m, "columns", domain=j)
    columns[j] = gp.Sum(i, x[i, j]) == c
    distance = gp.Sum([i, j], gp.math.sqr(i.val - j.val) * x[i, j])
    model = gp.Model(m, "coins", equations=[rows, columns], problem="MIP", sense="min", objective=distance)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    return {"objective_5_2": place(5, 2), "objective_31_14": place(31, 14)}


if __name__ == "__main__":
    print(solve())
