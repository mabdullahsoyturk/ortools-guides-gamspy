"""Two parallel machines with a limit on the total width of the running jobs (gate_scheduling_sat.py).

Time-indexed model. At most two jobs run at any time, which is enough to assign them to two identical machines.
"""

import gamspy as gp

JOBS = [  # duration, width
    *((3, 3), (2, 5), (1, 3), (3, 7), (7, 3), (2, 2), (2, 2), (5, 5)),
    *((10, 2), (4, 3), (2, 6), (1, 2), (6, 8), (4, 5), (3, 7)),
]
MAX_WIDTH, MACHINES = 10, 2


def solve():
    horizon = sum(d for d, _ in JOBS)
    m = gp.Container()
    j = gp.Set(m, "j", records=range(len(JOBS)), description="jobs")
    t = gp.Set(m, "t", records=range(horizon), description="time slots")
    s = gp.Alias(m, "s", t)
    duration = gp.Parameter(m, "duration", domain=j, records=[(k, d) for k, (d, _) in enumerate(JOBS)])
    width = gp.Parameter(m, "width", domain=j, records=[(k, w) for k, (_, w) in enumerate(JOBS)])
    x = gp.Variable(m, "x", type="binary", domain=[j, t], description="job j starts in slot t")
    makespan = gp.Variable(m, "makespan", type="integer")
    makespan.up = horizon

    once = gp.Equation(m, "once", domain=j)
    once[j] = gp.Sum(t.where[t.val + duration[j] <= horizon], x[j, t]) == 1
    running = gp.Domain(j, s).where[(s.val <= t.val) & (s.val > t.val - duration[j])]
    machines = gp.Equation(m, "machines", domain=t)
    machines[t] = gp.Sum(running, x[j, s]) <= MACHINES
    widths = gp.Equation(m, "widths", domain=t)
    widths[t] = gp.Sum(running, width[j] * x[j, s]) <= MAX_WIDTH
    end = gp.Equation(m, "end", domain=j)
    end[j] = makespan >= gp.Sum(t, t.val * x[j, t]) + duration[j]
    model = gp.Model(
        m, "gates", equations=[once, machines, widths, end], problem="MIP", sense="min", objective=makespan
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
