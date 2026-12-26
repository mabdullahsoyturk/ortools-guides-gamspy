"""Assignment model shared by the assignment samples: every task gets one worker."""

import gamspy as gp


def build(costs):
    """Return the container, the sets of workers and tasks, the binary x, the task cover and the cost."""
    m = gp.Container()
    w = gp.Set(m, "w", records=range(len(costs)), description="workers")
    t = gp.Set(m, "t", records=range(len(costs[0])), description="tasks")
    cost = gp.Parameter(
        m, "cost", domain=[w, t], records=[(i, j, v) for i, row in enumerate(costs) for j, v in enumerate(row)]
    )
    x = gp.Variable(m, "x", type="binary", domain=[w, t], description="worker w does task t")
    one_worker = gp.Equation(m, "one_worker", domain=t, description="each task is assigned to exactly one worker")
    one_worker[t] = gp.Sum(w, x[w, t]) == 1
    return m, w, t, x, one_worker, gp.Sum([w, t], cost[w, t] * x[w, t])


def at_most_one_task(m, w, t, x):
    one_task = gp.Equation(m, "one_task", domain=w, description="each worker takes at most one task")
    one_task[w] = gp.Sum(t, x[w, t]) <= 1
    return one_task


def solve(m, equations, cost):
    model = gp.Model(m, "assignment", equations=equations, problem="MIP", sense="min", objective=cost)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def pairs(x):
    return sorted((int(i), int(j)) for (i, j), level in x.toDict().items() if level > 0.5)
