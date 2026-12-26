"""Reconstruct the arrival order of six marathon runners from seven statements (marathon2.py)."""

import _c_pool
import gamspy as gp

RUNNERS = ["Dominique", "Ignace", "Naren", "Olivier", "Philippe", "Pascal"]
BEFORE = [(a, b) for a in ("Dominique", "Pascal", "Ignace") for b in ("Naren", "Olivier")]


def solve():
    n = len(RUNNERS)
    m = gp.Container()
    p = gp.Set(m, "p", records=range(1, n + 1), description="places")
    r = gp.Set(m, "r", records=RUNNERS, description="runners")
    s = gp.Alias(m, "s", r)
    before = gp.Set(m, "before", domain=[r, s], records=BEFORE, description="r arrives before s")
    x = gp.Variable(m, "x", type="binary", domain=[r, p], description="runner r is at place p")
    place = gp.Variable(m, "place", type="positive", domain=r)
    x.fx["Olivier", str(n)] = 0
    x.fx["Dominique", p].where[p.val >= 3] = 0
    x.fx["Philippe", p].where[p.val > 4] = 0
    x.fx["Ignace", p].where[(p.val >= 2) & (p.val <= 4)] = 0

    one_place = gp.Equation(m, "one_place", domain=r)
    one_place[r] = gp.Sum(p, x[r, p]) == 1
    one_runner = gp.Equation(m, "one_runner", domain=p)
    one_runner[p] = gp.Sum(r, x[r, p]) == 1
    number = gp.Equation(m, "number", domain=r)
    number[r] = place[r] == gp.Sum(p, p.val * x[r, p])
    precedes = gp.Equation(m, "precedes", domain=[r, s])
    precedes[before[r, s]] = place[r] + 1 <= place[s]
    three_places = gp.Equation(m, "three_places")
    three_places[...] = place["Pascal"] + 3 == place["Naren"]
    model = gp.Model(m, "marathon", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = [{name: int(q) for name, q in s} for (s,) in _c_pool.enumerate_solutions(model, x)]
    return {"solutions": [[places[name] for name in RUNNERS] for places in solutions]}


if __name__ == "__main__":
    print(solve())
