"""Shortest makespan of ten jobs that pass five machines in the same order (permutation_flow_shop.py).

Upstream uses interval variables with a circuit. This model gives every job a position in the common sequence
(Wagner's formulation) and tracks the completion time of each position on each machine.
"""

import gamspy as gp

TIMES = [
    [79, 67, 10, 48, 52],
    [40, 40, 57, 21, 54],
    [48, 93, 49, 11, 79],
    [16, 23, 19, 2, 38],
    [38, 90, 57, 73, 3],
    [76, 13, 99, 98, 55],
    [73, 85, 40, 20, 85],
    [34, 6, 27, 53, 21],
    [38, 6, 35, 28, 44],
    [32, 11, 11, 34, 27],
]


def solve():
    n_jobs, n_machines = len(TIMES), len(TIMES[0])
    m = gp.Container()
    p = gp.Set(m, "p", records=range(1, n_jobs + 1), description="positions")
    j = gp.Set(m, "j", records=[f"job{k}" for k in range(1, n_jobs + 1)], description="jobs")
    k = gp.Set(m, "k", records=[f"machine{r}" for r in range(1, n_machines + 1)], description="machines")
    records = [(f"job{a}", f"machine{b}", v) for a, row in enumerate(TIMES, 1) for b, v in enumerate(row, 1)]
    time = gp.Parameter(m, "time", domain=[j, k], records=records)
    x = gp.Variable(m, "x", type="binary", domain=[j, p], description="job j is at position p")
    end = gp.Variable(m, "end", type="positive", domain=[p, k], description="completion of position p on machine k")
    makespan = gp.Variable(m, "makespan", type="positive")

    one_position = gp.Equation(m, "one_position", domain=j)
    one_position[j] = gp.Sum(p, x[j, p]) == 1
    one_job = gp.Equation(m, "one_job", domain=p)
    one_job[p] = gp.Sum(j, x[j, p]) == 1
    duration = gp.Sum(j, time[j, k] * x[j, p])
    after_job = gp.Equation(m, "after_job", domain=[p, k])
    after_job[p, k] = end[p, k] >= end[p.lag(1), k] + duration
    after_machine = gp.Equation(m, "after_machine", domain=[p, k])
    after_machine[p, k] = end[p, k] >= end[p, k.lag(1)] + duration
    last = gp.Equation(m, "last")
    last[...] = makespan >= end[str(n_jobs), f"machine{n_machines}"]
    model = gp.Model(m, "flow_shop", equations=m.getEquations(), problem="MIP", sense="min", objective=makespan)
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value)}


if __name__ == "__main__":
    print(solve())
