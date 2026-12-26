"""Start four projects as early as possible with limited staff in three roles (project_scheduling_sat.py).

At most two projects run at a time, senior staff (role S) can serve one, and of the two juniors (role J) one is absent
in the first seven periods. Binaries mark the start period, so every cumulative constraint is one sum per period.
"""

import gamspy as gp

DURATION = {"P1": 3, "P2": 8, "P3": 3, "P4": 4}
STAFF = {"A": {"P1": 1, "P2": 1, "P3": 1, "P4": 1}, "S": {"P2": 1}, "J": {"P1": 1, "P3": 2, "P4": 1}}
AVAILABLE = {"A": [2] * 10, "S": [1] * 10, "J": [1] * 7 + [2] * 3}
PERIODS = 10


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(PERIODS), description="periods")
    u = gp.Alias(m, "u", t)
    p = gp.Set(m, "p", records=list(DURATION), description="projects")
    r = gp.Set(m, "r", records=list(STAFF), description="roles")
    duration = gp.Parameter(m, "duration", domain=p, records=list(DURATION.items()))
    needs = [(role, project, v) for role, row in STAFF.items() for project, v in row.items()]
    staff = gp.Parameter(m, "staff", domain=[r, p], records=needs)
    levels = [(role, k, v) for role, row in AVAILABLE.items() for k, v in enumerate(row)]
    available = gp.Parameter(m, "available", domain=[r, t], records=levels)
    x = gp.Variable(m, "x", type="binary", domain=[p, t], description="project p starts in period t")
    x.fx[p, t].where[t.val + duration[p] > PERIODS] = 0

    once = gp.Equation(m, "once", domain=p)
    once[p] = gp.Sum(t, x[p, t]) == 1
    capacity = gp.Equation(m, "capacity", domain=[r, t])
    running = (u.val <= t.val) & (u.val > t.val - duration[p])
    capacity[r, t] = gp.Sum(gp.Domain(p, u).where[running], staff[r, p] * x[p, u]) <= available[r, t]
    starts = gp.Sum([p, t], t.val * x[p, t])
    model = gp.Model(m, "projects", equations=m.getEquations(), problem="MIP", sense="min", objective=starts)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "starts": [int(row.argmax()) for row in x.toDense()]}


if __name__ == "__main__":
    print(solve())
