"""Fewest people needed to move four pieces of furniture within 160 minutes (furniture_moving.py).

Upstream writes the cumulative constraint as one sum per minute over reified start times. Here a binary marks the start
minute of each piece, which gives the same sums directly.
"""

import gamspy as gp

DURATION = {"piano": 30, "chair": 10, "bed": 15, "table": 15}
PEOPLE = {"piano": 3, "chair": 1, "bed": 3, "table": 2}
LATEST_START = 160


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(LATEST_START + max(DURATION.values()) + 1), description="minutes")
    u = gp.Alias(m, "u", t)
    i = gp.Set(m, "i", records=list(DURATION), description="pieces of furniture")
    duration = gp.Parameter(m, "duration", domain=i, records=list(DURATION.items()))
    people = gp.Parameter(m, "people", domain=i, records=list(PEOPLE.items()))
    start = gp.Variable(m, "start", type="binary", domain=[i, t], description="piece i starts in minute t")
    start.fx[i, t].where[t.val > LATEST_START] = 0
    resources = gp.Variable(m, "resources", type="integer", description="people present")
    resources.up = 10

    once = gp.Equation(m, "once", domain=i)
    once[i] = gp.Sum(t, start[i, t]) == 1
    cumulative = gp.Equation(m, "cumulative", domain=t)
    running = (u.val <= t.val) & (u.val > t.val - duration[i])
    cumulative[t] = gp.Sum(gp.Domain(i, u).where[running], people[i] * start[i, u]) <= resources
    model = gp.Model(m, "moving", equations=m.getEquations(), problem="MIP", sense="min", objective=resources)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
