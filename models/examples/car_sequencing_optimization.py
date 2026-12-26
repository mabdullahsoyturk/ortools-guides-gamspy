"""Shortest car sequence that respects the capacities of the option stations (car_sequencing_optimization_sat.py).

Empty slots may be inserted between the 30 cars. Per option, only a limited number of cars in any window of consecutive
slots may have it.
"""

import gamspy as gp

OPTIONS = {  # option: (cars, window length, car classes with the option)
    "o1": (1, 3, ["c1"]),
    "o2": (1, 2, ["c2", "c3"]),
    "o3": (1, 3, ["c4", "c5"]),
    "o4": (2, 5, ["c1", "c4"]),
    "o5": (1, 5, ["c2", "c6"]),
}
DEMAND = {f"c{k}": 5 for k in range(1, 7)}
SLOTS = 50


def solve():
    m = gp.Container()
    c = gp.Set(m, "c", records=list(DEMAND), description="car classes")
    s = gp.Set(m, "s", records=range(1, SLOTS + 1), description="slots")
    w = gp.Alias(m, "w", s)
    o = gp.Set(m, "o", records=list(OPTIONS), description="options")
    has = gp.Set(m, "has", domain=[c, o], records=[(k, name) for name, (_, _, ks) in OPTIONS.items() for k in ks])
    demand = gp.Parameter(m, "demand", domain=c, records=list(DEMAND.items()))
    limit = gp.Parameter(m, "limit", domain=o, records=[(name, v[0]) for name, v in OPTIONS.items()])
    window = gp.Parameter(m, "window", domain=o, records=[(name, v[1]) for name, v in OPTIONS.items()])
    x = gp.Variable(m, "x", type="binary", domain=[c, s], description="car of class c in slot s")
    active = gp.Variable(m, "active", type="binary", domain=s, description="slot s is before the end of the sequence")

    one_car = gp.Equation(m, "one_car", domain=s)
    one_car[s] = gp.Sum(c, x[c, s]) <= active[s]
    ordered = gp.Equation(m, "ordered", domain=s)
    ordered[s].where[gp.Ord(s) > 1] = active[s] <= active[s.lag(1)]
    produce = gp.Equation(m, "produce", domain=c)
    produce[c] = gp.Sum(s, x[c, s]) == demand[c]
    station = gp.Equation(m, "station", domain=[o, s])
    inside = (gp.Ord(w) >= gp.Ord(s)) & (gp.Ord(w) < gp.Ord(s) + window[o])
    station[o, s].where[gp.Ord(s) + window[o] - 1 <= SLOTS] = (
        gp.Sum(gp.Domain(c, w).where[has[c, o] & inside], x[c, w]) <= limit[o]
    )
    model = gp.Model(
        m,
        "cars",
        equations=[one_car, ordered, produce, station],
        problem="MIP",
        sense="min",
        objective=gp.Sum(s, active[s]),
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
