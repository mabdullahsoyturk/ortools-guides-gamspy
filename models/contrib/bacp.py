"""Balanced academic curriculum: spread 66 courses over 12 periods with the least maximum load (bacp.py).

A course must be taken in a later period than its prerequisites. The data file also gives minimum and maximum credits
per period; upstream reads but does not use them, and neither does this model.
"""

from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "contrib" / "bacp.txt"


def read_data(path):
    lines = [[int(v) for v in line.split()] for line in path.read_text().splitlines()]
    _, periods, _, _, n_prerequisites = lines[0]
    pairs = lines[2]
    return lines[1], periods, [(pairs[2 * k], pairs[2 * k + 1]) for k in range(n_prerequisites)]


def solve():
    course_credits, periods, prerequisites = read_data(DATA)
    m = gp.Container()
    c = gp.Set(m, "c", records=[f"course{k}" for k in range(len(course_credits))], description="courses")
    d = gp.Alias(m, "d", c)
    p = gp.Set(m, "p", records=range(1, periods + 1), description="periods")
    q = gp.Alias(m, "q", p)
    before = gp.Set(m, "before", domain=[c, d], records=[(f"course{a}", f"course{b}") for a, b in prerequisites])
    credit = gp.Parameter(m, "credit", domain=c, records=[(f"course{k}", v) for k, v in enumerate(course_credits)])
    x = gp.Variable(m, "x", type="binary", domain=[c, p], description="course c is taken in period p")
    load = gp.Variable(m, "load", type="positive", domain=p, description="credits in period p")
    heaviest = gp.Variable(m, "heaviest", type="integer")

    taken = gp.Equation(m, "taken", domain=c)
    taken[c] = gp.Sum(p, x[c, p]) == 1
    loads = gp.Equation(m, "loads", domain=p)
    loads[p] = load[p] == gp.Sum(c, credit[c] * x[c, p])
    order = gp.Equation(m, "order", domain=[c, d, p], description="d up to period p needs c before period p")
    order[before[c, d], p] = gp.Sum(q.where[q.val <= p.val], x[d, q]) <= gp.Sum(q.where[q.val < p.val], x[c, q])
    maximum = gp.Equation(m, "maximum", domain=p)
    maximum[p] = heaviest >= load[p]
    model = gp.Model(m, "bacp", equations=m.getEquations(), problem="MIP", sense="min", objective=heaviest)
    model.solve(options=gp.Options(relative_optimality_gap=0, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value), "total_credits": round(sum(load.toDense()))}


if __name__ == "__main__":
    print(solve())
