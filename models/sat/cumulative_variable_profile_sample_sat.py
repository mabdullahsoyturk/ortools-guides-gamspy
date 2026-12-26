"""Select and schedule tasks within a minimum and maximum load profile (cumulative_variable_profile_sample_sat.py).

Upstream plans in minutes with two cumulative constraints. All durations and profile periods are multiples of 10
minutes; rounding the starts of a feasible schedule down to multiples of 10 keeps it feasible, so a time-indexed model
with 10-minute slots has the same optimum. Equal tasks are counted per type, which removes symmetric solutions.
"""

from collections import Counter

import gamspy as gp

SLOT = 10  # minutes
MAX_LOAD = [0, 0, 3, 6, 8, 12, 8, 12, 10, 6, 4, 0]  # per period of two hours
MIN_LOAD = [0, 0, 0, 0, 3, 3, 1, 3, 3, 1, 1, 0]
TASKS = [  # duration in minutes, load, priority (1 is the highest)
    *((60, 3, 2), (180, 2, 1), (240, 5, 3), (90, 4, 2), (120, 3, 1), (300, 3, 3), (120, 1, 2), (100, 5, 2)),
    *((110, 2, 1), (300, 5, 3), (90, 4, 2), (120, 3, 1), (250, 3, 3), (120, 1, 2), (40, 5, 3), (70, 4, 2)),
    *((90, 8, 1), (40, 3, 3), (120, 5, 2), (60, 3, 2), (180, 2, 1), (240, 5, 3), (90, 4, 2), (120, 3, 1)),
    *((300, 3, 3), (120, 1, 2), (100, 5, 2), (110, 2, 1), (300, 5, 3), (90, 4, 2)),
]


def solve():
    slots = 24 * 60 // SLOT
    per_period = slots // len(MAX_LOAD)
    types = Counter(TASKS)
    names = [f"type{n}" for n in range(1, len(types) + 1)]
    m = gp.Container()
    t = gp.Set(m, "t", records=names, description="types of equal tasks")
    k = gp.Set(m, "k", records=range(slots), description="time slots")
    s = gp.Alias(m, "s", k)
    length = gp.Parameter(m, "length", domain=t, records=[(n, d // SLOT) for n, (d, _, _) in zip(names, types)])
    load = gp.Parameter(m, "load", domain=t, records=[(n, v) for n, (_, v, _) in zip(names, types)])
    copies = gp.Parameter(m, "copies", domain=t, records=list(zip(names, types.values())))
    worst = max(p for _, _, p in TASKS)
    value = gp.Parameter(m, "value", domain=t, records=[(n, worst + 1 - p) for n, (_, _, p) in zip(names, types)])
    max_load = gp.Parameter(m, "max_load", domain=k, records=[(n, MAX_LOAD[n // per_period]) for n in range(slots)])
    min_load = gp.Parameter(m, "min_load", domain=k, records=[(n, MIN_LOAD[n // per_period]) for n in range(slots)])

    starts = gp.Variable(m, "starts", type="integer", domain=[t, k], description="tasks that start in slot k")
    starts.up[t, k] = copies[t]
    fits = gp.Set(m, "fits", domain=[t, k], description="t can start in slot k")
    fits[t, k] = gp.Ord(k) + length[t] - 1 <= gp.Card(k)
    running = gp.Set(m, "running", domain=[t, k, k], description="t runs in slot k if it starts in slot s")
    running[t, k, s].where[fits[t, s]] = (gp.Ord(s) <= gp.Ord(k)) & (gp.Ord(s) > gp.Ord(k) - length[t])

    available = gp.Equation(m, "available", domain=t)
    available[t] = gp.Sum(fits[t, k], starts[t, k]) <= copies[t]
    total = gp.Sum(running[t, k, s], load[t] * starts[t, s])
    not_above = gp.Equation(m, "not_above", domain=k)
    not_above[k] = total <= max_load[k]
    not_below = gp.Equation(m, "not_below", domain=k)
    not_below[k] = total >= min_load[k]

    model = gp.Model(
        m,
        "profile",
        equations=[available, not_above, not_below],
        problem="MIP",
        sense="max",
        objective=gp.Sum(fits[t, k], value[t] * starts[t, k]),
    )
    # The objective is integral, so a gap below 1 proves optimality.
    model.solve(options=gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
