"""Linear sum assignment solved as an LP (assignment_linear_sum_assignment.py).

The constraint matrix is totally unimodular, so the LP has integral vertices.
"""

import gamspy as gp

COSTS = [[90, 76, 75, 70], [35, 85, 55, 65], [125, 95, 90, 105], [45, 110, 95, 115]]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(4), description="workers")
    j = gp.Set(m, "j", records=range(4), description="tasks")
    cost = gp.Parameter(
        m, "cost", domain=[i, j], records=[(r, c, v) for r, row in enumerate(COSTS) for c, v in enumerate(row)]
    )
    x = gp.Variable(m, "x", type="positive", domain=[i, j])
    worker = gp.Equation(m, "worker", domain=i)
    worker[i] = gp.Sum(j, x[i, j]) == 1
    task = gp.Equation(m, "task", domain=j)
    task[j] = gp.Sum(i, x[i, j]) == 1
    model = gp.Model(
        m,
        "assignment",
        equations=[worker, task],
        problem="LP",
        sense="min",
        objective=gp.Sum([i, j], cost[i, j] * x[i, j]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
