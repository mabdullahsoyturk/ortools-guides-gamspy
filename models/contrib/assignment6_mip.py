"""Assignment of eight tasks to eight agents, the example `assign` of GLPK (assignment6_mip.py).

The number of the agent of every task and the cost of every agent are variables, as in the upstream model.
"""

import gamspy as gp

COST = [
    [13, 21, 20, 12, 8, 26, 22, 11],
    [12, 36, 25, 41, 40, 11, 4, 8],
    [35, 32, 13, 36, 26, 21, 13, 37],
    [34, 54, 7, 8, 12, 22, 11, 40],
    [21, 6, 45, 18, 24, 34, 12, 48],
    [42, 19, 39, 15, 14, 16, 28, 46],
    [16, 34, 38, 3, 34, 40, 22, 24],
    [26, 20, 5, 17, 45, 31, 37, 43],
]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"agent{k}" for k in range(len(COST))], description="agents")
    j = gp.Set(m, "j", records=[f"task{k}" for k in range(len(COST[0]))], description="tasks")
    records = [(f"agent{r}", f"task{c}", v) for r, row in enumerate(COST) for c, v in enumerate(row)]
    cost = gp.Parameter(m, "cost", domain=[i, j], records=records)
    x = gp.Variable(m, "x", type="binary", domain=[i, j], description="agent i performs task j")
    assigned = gp.Variable(m, "assigned", type="positive", domain=i, description="number of the task of agent i")
    costs = gp.Variable(m, "costs", type="positive", domain=i, description="cost of agent i")

    one_task = gp.Equation(m, "one_task", domain=i)
    one_task[i] = gp.Sum(j, x[i, j]) <= 1
    done = gp.Equation(m, "done", domain=j)
    done[j] = gp.Sum(i, x[i, j]) == 1
    number = gp.Equation(m, "number", domain=i)
    number[i] = assigned[i] == gp.Sum(j, (gp.Ord(j) - 1) * x[i, j])
    agent_cost = gp.Equation(m, "agent_cost", domain=i)
    agent_cost[i] = costs[i] == gp.Sum(j, cost[i, j] * x[i, j])
    total = gp.Sum([i, j], cost[i, j] * x[i, j])
    model = gp.Model(m, "assignment6", equations=m.getEquations(), problem="MIP", sense="min", objective=total)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": model.objective_value,
        "assigned": [round(v) for v in assigned.toDense()],
        "costs": [round(v) for v in costs.toDense()],
    }


if __name__ == "__main__":
    print(solve())
