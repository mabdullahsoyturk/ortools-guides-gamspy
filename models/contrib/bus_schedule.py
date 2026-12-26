"""Fewest buses for six four-hour slots of a day, and all schedules with that number (bus_schedule.py).

A bus drives for two consecutive slots. The demand of the last slot must be met exactly, all others at least.
"""

import _c_pool
import gamspy as gp

DEMAND = [8, 10, 7, 12, 4, 4]


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(1, len(DEMAND) + 1), description="time slots")
    demand = gp.Parameter(m, "demand", domain=t, records=list(enumerate(DEMAND, start=1)))
    x = gp.Variable(m, "x", type="integer", domain=t, description="buses that start in slot t")
    x.up[t] = sum(DEMAND)
    # buses that started in slot t or t+1 drive in slot t+1; the day is a circle
    cover = gp.Equation(m, "cover", domain=t)
    cover[t].where[gp.Ord(t) < gp.Card(t)] = x[t] + x[t.lead(1, "circular")] >= demand[t]
    exact = gp.Equation(m, "exact", domain=t)
    exact[t].where[gp.Ord(t) == gp.Card(t)] = x[t] + x[t.lead(1, "circular")] == demand[t]
    buses = gp.Sum(t, x[t])
    model = gp.Model(m, "buses", equations=[cover, exact], problem="MIP", sense="min", objective=buses)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    fewest = round(model.objective_value)

    fixed = gp.Equation(m, "fixed")
    fixed[...] = buses == fewest
    every = gp.Model(m, "every", equations=[cover, exact, fixed], problem="MIP", sense="feasibility")
    schedules = [[round(s.get(str(k), 0)) for k in range(1, 7)] for (s,) in _c_pool.enumerate_solutions(every, x)]
    return {"objective": fewest, "n_solutions": len(schedules), "solutions": sorted(schedules)}


if __name__ == "__main__":
    print(solve())
