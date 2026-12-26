"""Assign four tasks to five machines at the least cost; one machine stays idle (assignment.py)."""

import gamspy as gp

COST = [[14, 5, 8, 7, 15], [2, 12, 6, 5, 3], [7, 8, 3, 9, 7], [2, 4, 6, 10, 1]]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"task{k}" for k in range(len(COST))], description="tasks")
    j = gp.Set(m, "j", records=[f"machine{k}" for k in range(len(COST[0]))], description="machines")
    records = [(f"task{r}", f"machine{c}", v) for r, row in enumerate(COST) for c, v in enumerate(row)]
    cost = gp.Parameter(m, "cost", domain=[i, j], records=records)
    x = gp.Variable(m, "x", type="binary", domain=[i, j], description="machine j performs task i")

    done = gp.Equation(m, "done", domain=i, description="every task is performed once")
    done[i] = gp.Sum(j, x[i, j]) == 1
    one_task = gp.Equation(m, "one_task", domain=j, description="at most one task per machine")
    one_task[j] = gp.Sum(i, x[i, j]) <= 1
    total = gp.Sum([i, j], cost[i, j] * x[i, j])
    model = gp.Model(m, "assignment", equations=m.getEquations(), problem="MIP", sense="min", objective=total)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
