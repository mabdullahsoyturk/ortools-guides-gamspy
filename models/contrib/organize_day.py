"""All ways to place four errands between 9 and 17 o'clock without overlap (organize_day.py).

Binaries mark the start hour of every errand, so that the pairwise no-overlap rules become one constraint per hour.
"""

import _c_pool
import gamspy as gp

DURATION = {"work": 4, "mail": 1, "shop": 2, "bank": 1}
BEFORE = [("bank", "shop"), ("mail", "work")]
BEGIN, END, EARLIEST_WORK = 9, 17, 11


def solve():
    m = gp.Container()
    h = gp.Set(m, "h", records=[f"h{k}" for k in range(BEGIN, END)], description="hours")
    g = gp.Alias(m, "g", h)
    hour = gp.Parameter(m, "hour", domain=h, records=[(f"h{k}", k) for k in range(BEGIN, END)])
    i = gp.Set(m, "i", records=list(DURATION), description="errands")
    j = gp.Alias(m, "j", i)
    before = gp.Set(m, "before", domain=[i, j], records=BEFORE)
    duration = gp.Parameter(m, "duration", domain=i, records=list(DURATION.items()))
    x = gp.Variable(m, "x", type="binary", domain=[i, h], description="errand i begins at hour h")
    x.fx[i, h].where[hour[h] + duration[i] > END] = 0
    x.fx["work", h].where[hour[h] < EARLIEST_WORK] = 0

    once = gp.Equation(m, "once", domain=i)
    once[i] = gp.Sum(h, x[i, h]) == 1
    no_overlap = gp.Equation(m, "no_overlap", domain=h)
    running = (hour[g] <= hour[h]) & (hour[g] > hour[h] - duration[i])
    no_overlap[h] = gp.Sum(gp.Domain(i, g).where[running], x[i, g]) <= 1
    order = gp.Equation(m, "order", domain=[i, j])
    order[before[i, j]] = gp.Sum(h, hour[h] * x[i, h]) + duration[i] <= gp.Sum(h, hour[h] * x[j, h])
    model = gp.Model(m, "day", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = [{e: int(t[1:]) for e, t in s} for (s,) in _c_pool.enumerate_solutions(model, x)]
    return {"solutions": sorted([begin[e] for e in DURATION] for begin in solutions)}


if __name__ == "__main__":
    print(solve())
