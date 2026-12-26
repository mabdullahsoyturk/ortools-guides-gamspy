"""Knapsack with eleven items (knapsack_cp.py)."""

import gamspy as gp

VALUES = [15, 100, 90, 60, 40, 15, 10, 1, 12, 12, 100]
WEIGHTS = [2, 20, 20, 30, 40, 30, 60, 10, 21, 12, 2]
CAPACITY = 102


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(VALUES)), description="items")
    value = gp.Parameter(m, "value", domain=i, records=list(enumerate(VALUES)))
    weight = gp.Parameter(m, "weight", domain=i, records=list(enumerate(WEIGHTS)))
    x = gp.Variable(m, "x", type="binary", domain=i, description="1 if the item is packed")
    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= CAPACITY
    model = gp.Model(
        m, "knapsack", equations=[capacity], problem="MIP", sense="max", objective=gp.Sum(i, value[i] * x[i])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": [round(level) for level in x.toDict().values()]}


if __name__ == "__main__":
    print(solve())
