"""Pack items of maximum value into five bins (multiple_knapsack_mip.py, multiple_knapsack_sat.py)."""

import gamspy as gp

WEIGHTS = [48, 30, 42, 36, 36, 48, 42, 42, 36, 24, 30, 30, 42, 36, 36]
VALUES = [10, 30, 25, 50, 35, 30, 15, 40, 30, 35, 45, 10, 20, 30, 25]
CAPACITIES = [100, 100, 100, 100, 100]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(WEIGHTS)), description="items")
    b = gp.Set(m, "b", records=range(len(CAPACITIES)), description="bins")
    weight = gp.Parameter(m, "weight", domain=i, records=list(enumerate(WEIGHTS)))
    value = gp.Parameter(m, "value", domain=i, records=list(enumerate(VALUES)))
    capacity = gp.Parameter(m, "capacity", domain=b, records=list(enumerate(CAPACITIES)))

    x = gp.Variable(m, "x", type="binary", domain=[i, b], description="item i is packed in bin b")
    at_most_once = gp.Equation(m, "at_most_once", domain=i)
    at_most_once[i] = gp.Sum(b, x[i, b]) <= 1
    fits = gp.Equation(m, "fits", domain=b)
    fits[b] = gp.Sum(i, weight[i] * x[i, b]) <= capacity[b]

    model = gp.Model(
        m,
        "knapsacks",
        equations=[at_most_once, fits],
        problem="MIP",
        sense="max",
        objective=gp.Sum([i, b], value[i] * x[i, b]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
