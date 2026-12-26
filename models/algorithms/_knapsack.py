"""Multidimensional 0-1 knapsack shared by both knapsack samples."""

import gamspy as gp


def solve(values, weights, capacities):
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(values)), description="items")
    d = gp.Set(m, "d", records=range(len(capacities)), description="dimensions")
    value = gp.Parameter(m, "value", domain=i, records=list(enumerate(values)))
    weight = gp.Parameter(
        m, "weight", domain=[d, i], records=[(k, n, v) for k, row in enumerate(weights) for n, v in enumerate(row)]
    )
    capacity = gp.Parameter(m, "capacity", domain=d, records=list(enumerate(capacities)))
    x = gp.Variable(m, "x", type="binary", domain=i, description="item i is packed")
    fits = gp.Equation(m, "fits", domain=d)
    fits[d] = gp.Sum(i, weight[d, i] * x[i]) <= capacity[d]
    model = gp.Model(m, "knapsack", equations=[fits], problem="MIP", sense="max", objective=gp.Sum(i, value[i] * x[i]))
    # All values are integers, so a gap below 1 proves optimality.
    model.solve(options=gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value, "packed": [int(n) for n, level in x.toDict().items() if level > 0.5]}
