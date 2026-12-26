"""Plan installers' days so that the appointment types are near their ideal ratios (appointments.py).

Upstream enumerates the feasible days (480 to 540 minutes) with CP-SAT. There are only a few, so they are listed
directly here; the selection of one day plan per installer is the optimization model.
"""

from itertools import product

import gamspy as gp

TYPES = {"Type1": (0.45, 90), "Type2": (0.30, 120), "Type3": (0.25, 180)}  # ideal ratio, minutes
COMMUTE, LOAD_MIN, LOAD_MAX, WORKERS = 30, 480, 540, 98


def solve():
    minutes = [duration + COMMUTE for _, duration in TYPES.values()]
    days = [
        day
        for day in product(*(range(LOAD_MAX // size + 1) for size in minutes))
        if LOAD_MIN <= sum(count * size for count, size in zip(day, minutes)) <= LOAD_MAX
    ]
    m = gp.Container()
    p = gp.Set(m, "p", records=range(len(days)), description="day plans")
    t = gp.Set(m, "t", records=list(TYPES), description="appointment types")
    records = [(k, name, count) for k, day in enumerate(days) for name, count in zip(TYPES, day)]
    contains = gp.Parameter(m, "contains", domain=[p, t], records=records)
    ratio = gp.Parameter(m, "ratio", domain=t, records=[(name, share) for name, (share, _) in TYPES.items()])
    used = gp.Variable(m, "used", type="integer", domain=p, description="installers with day plan p")
    used.up[p] = WORKERS
    deviation = gp.Variable(m, "deviation", type="positive", domain=t)

    done = gp.Sum(p, contains[p, t] * used[p])
    k = gp.Alias(m, "k", t)
    total = gp.Sum([p, k], contains[p, k] * used[p])
    fleet = gp.Equation(m, "fleet")
    fleet[...] = gp.Sum(p, used[p]) == WORKERS
    above = gp.Equation(m, "above", domain=t)
    above[t] = deviation[t] >= done - ratio[t] * total
    below = gp.Equation(m, "below", domain=t)
    below[t] = deviation[t] >= ratio[t] * total - done
    model = gp.Model(
        m,
        "appointments",
        equations=[fleet, above, below],
        problem="MIP",
        sense="max",
        objective=total - gp.Sum(t, deviation[t]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "n_day_plans": len(days)}


if __name__ == "__main__":
    print(solve())
