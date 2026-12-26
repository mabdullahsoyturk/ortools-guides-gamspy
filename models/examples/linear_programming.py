"""Three-variable production LP with dual values and activities (linear_programming.py)."""

import gamspy as gp

PROFIT = {"x1": 10, "x2": 6, "x3": 4}
LIMITS = {"c0": 600, "c1": 300, "c2": 100}
USE = {"c0": [10, 4, 5], "c1": [2, 2, 6], "c2": [1, 1, 1]}


def solve():
    m = gp.Container()
    j = gp.Set(m, "j", records=list(PROFIT), description="products")
    i = gp.Set(m, "i", records=list(LIMITS), description="resources")
    profit = gp.Parameter(m, "profit", domain=j, records=list(PROFIT.items()))
    limit = gp.Parameter(m, "limit", domain=i, records=list(LIMITS.items()))
    use = gp.Parameter(m, "use", domain=[i, j], records=[(r, p, v) for r in USE for p, v in zip(PROFIT, USE[r])])
    x = gp.Variable(m, "x", type="positive", domain=j)
    resource = gp.Equation(m, "resource", domain=i)
    resource[i] = gp.Sum(j, use[i, j] * x[j]) <= limit[i]
    model = gp.Model(m, "lp", equations=[resource], problem="LP", sense="max", objective=gp.Sum(j, profit[j] * x[j]))
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": model.objective_value,
        "x": x.toDense().tolist(),
        "dual": resource.records["marginal"].tolist(),
        "activity": resource.records["level"].tolist(),
    }


if __name__ == "__main__":
    print(solve())
