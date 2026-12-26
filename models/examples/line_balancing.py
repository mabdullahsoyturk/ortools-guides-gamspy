"""Simple assembly line balancing: fewest stations for a given cycle time (line_balancing_sat.py).

The instance is examples/python/testdata/salbp_20_1.alb. The Boolean and the scheduling model upstream describe the same
problem.
"""

import gamspy as gp

TIMES = [142, 34, 140, 214, 121, 279, 50, 282, 129, 175, 97, 132, 107, 132, 69, 169, 73, 231, 120, 186]
PRECEDENCES = [
    *((1, 6), (2, 7), (4, 8), (5, 9), (6, 10), (7, 11), (8, 12), (10, 13), (11, 13)),
    *((12, 14), (12, 15), (13, 16), (13, 17), (13, 18), (14, 20), (15, 19)),
]
CYCLE_TIME = 1000


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(1, len(TIMES) + 1), description="tasks")
    u = gp.Alias(m, "u", t)
    s = gp.Set(m, "s", records=range(1, 11), description="stations")
    time = gp.Parameter(m, "time", domain=t, records=list(enumerate(TIMES, start=1)))
    before = gp.Set(m, "before", domain=[t, t], records=PRECEDENCES)
    x = gp.Variable(m, "x", type="binary", domain=[t, s], description="task t is done at station s")
    used = gp.Variable(m, "used", type="binary", domain=s)

    once = gp.Equation(m, "once", domain=t)
    once[t] = gp.Sum(s, x[t, s]) == 1
    cycle = gp.Equation(m, "cycle", domain=s)
    cycle[s] = gp.Sum(t, time[t] * x[t, s]) <= CYCLE_TIME * used[s]
    order = gp.Equation(m, "order", domain=[t, t])
    order[before[t, u]] = gp.Sum(s, s.val * x[t, s]) <= gp.Sum(s, s.val * x[u, s])
    in_order = gp.Equation(m, "in_order", domain=s)
    in_order[s].where[gp.Ord(s) > 1] = used[s] <= used[s.lag(1)]
    model = gp.Model(
        m,
        "balancing",
        equations=[once, cycle, order, in_order],
        problem="MIP",
        sense="min",
        objective=gp.Sum(s, used[s]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
