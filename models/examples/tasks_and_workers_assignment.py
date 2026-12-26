"""Split workers and tasks into two groups with a low cost per worker (tasks_and_workers_assignment_sat.py).

Upstream divides the cost of a group by its number of workers, scaled by 1000 and rounded down. Here a binary gives the
number of workers of a group, and `ratio >= cost / size` is linearized. The result is scaled but not rounded; at the
optimum both are the same.
"""

import gamspy as gp

COSTS = [24, 10, 7, 2, 11, 16, 1, 13, 9, 27]
WORKERS, GROUPS, SCALE = 3, 2, 1000


def solve():
    m = gp.Container()
    k = gp.Set(m, "k", records=range(len(COSTS)), description="tasks")
    g = gp.Set(m, "g", records=[f"g{n}" for n in range(GROUPS)], description="groups")
    n = gp.Set(m, "n", records=[f"n{v}" for v in range(1, WORKERS + 1)], description="numbers of workers")
    workers = gp.Parameter(m, "workers", domain=n, records=[(f"n{v}", v) for v in range(1, WORKERS + 1)])
    cost = gp.Parameter(m, "cost", domain=k, records=list(enumerate(COSTS)))
    y = gp.Variable(m, "y", type="binary", domain=[k, g], description="task k is in group g")
    size = gp.Variable(m, "size", type="binary", domain=[g, n], description="group g has n workers")
    ratio = gp.Variable(m, "ratio", type="positive", description="largest cost per worker")

    once = gp.Equation(m, "once", domain=k)
    once[k] = gp.Sum(g, y[k, g]) == 1
    one_size = gp.Equation(m, "one_size", domain=g)
    one_size[g] = gp.Sum(n, size[g, n]) == 1
    staff = gp.Equation(m, "staff")
    staff[...] = gp.Sum([g, n], workers[n] * size[g, n]) == WORKERS
    total = sum(COSTS)
    average = gp.Equation(m, "average", domain=[g, n])
    average[g, n] = workers[n] * ratio >= gp.Sum(k, cost[k] * y[k, g]) - total * (1 - size[g, n])
    model = gp.Model(
        m,
        "teams",
        equations=[once, one_size, staff, average],
        problem="MIP",
        sense="min",
        objective=SCALE * ratio,
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
