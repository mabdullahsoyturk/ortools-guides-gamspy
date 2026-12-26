"""Schedule the competitions of a horse show in three arenas on three days (horse_jumping_show.py).

As upstream, every competition has a start time for every arena and day, also where it does not take place. All these
start times count in the objective, and in one arena and day they are all different.
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "horse_competitions.csv"
ARENAS = {"Main Stage": (9, 21), "Highlands": (9, 17), "Sawdust": (9, 17)}  # opening hours
DAYS, SLOT = 3, 30


def solve():
    with DATA.open() as file:
        shows = {r["name"]: (float(r["height"]), int(r["duration"]) // SLOT) for r in csv.DictReader(file)}
    slots = {name: (a * 60 // SLOT, b * 60 // SLOT) for name, (a, b) in ARENAS.items()}
    m = gp.Container()
    c = gp.Set(m, "c", records=list(shows), description="competitions")
    a = gp.Set(m, "a", records=list(ARENAS), description="arenas")
    d = gp.Set(m, "d", records=range(DAYS), description="days")
    s = gp.Set(m, "s", records=range(max(end for _, end in slots.values())), description="half hours since midnight")
    k = gp.Alias(m, "k", s)
    length = gp.Parameter(m, "length", domain=c, records=[(name, n) for name, (_, n) in shows.items()])
    fits = gp.Set(
        m,
        "fits",
        domain=[c, a, s],
        records=[(x, y, t) for x, (_, n) in shows.items() for y, (p, q) in slots.items() for t in range(p, q - n + 1)],
        description="possible start times",
    )
    start = gp.Variable(m, "start", type="binary", domain=[c, a, d, s], description="start time of c in a on day d")
    held = gp.Variable(m, "held", type="binary", domain=[c, a, d, s], description="c takes place at this time")

    one_time = gp.Equation(m, "one_time", domain=[c, a, d])
    one_time[c, a, d] = gp.Sum(fits[c, a, s], start[c, a, d, s]) == 1
    different = gp.Equation(m, "different", domain=[a, d, s])
    different[a, d, s] = gp.Sum(fits[c, a, s], start[c, a, d, s]) <= 1
    only_start = gp.Equation(m, "only_start", domain=[c, a, d, s])
    only_start[c, a, d, s].where[fits[c, a, s]] = held[c, a, d, s] <= start[c, a, d, s]
    once = gp.Equation(m, "once", domain=c)
    once[c] = gp.Sum([fits[c, a, s], d], held[c, a, d, s]) == 1
    no_overlap = gp.Equation(m, "no_overlap", domain=[a, d, s])
    no_overlap[a, d, s] = (
        gp.Sum(fits[c, a, k].where[(k.val <= s.val) & (k.val > s.val - length[c])], held[c, a, d, k]) <= 1
    )
    beginners = [(name, 0) for name, (height, _) in shows.items() if height <= 1.1]
    advanced = [(name, DAYS - 1) for name, (height, _) in shows.items() if height >= 1.5]
    fixed = gp.Set(m, "fixed", domain=[c, d], records=beginners + advanced, description="day of c is given")
    on_day = gp.Equation(m, "on_day", domain=[c, d])
    on_day[fixed[c, d]] = gp.Sum(fits[c, a, s], held[c, a, d, s]) == 1

    model = gp.Model(
        m,
        "show",
        equations=[one_time, different, only_start, once, no_overlap, on_day],
        problem="MIP",
        sense="max",
        objective=gp.Sum([fits[c, a, s], d], s.val * start[c, a, d, s]),
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
