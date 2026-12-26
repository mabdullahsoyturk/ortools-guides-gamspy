"""Cutting stock with five stock lengths as a flow over partial cut lengths (arc_flow_cutting_stock_sat.py).

A state is the length cut so far. An arc cuts 1 to n copies of an item length. Item lengths are added in increasing
order, so every pattern is a path. The cost of a path is the waste of the shortest stock length that fits.
All stock lengths are multiples of 1000 and the total item length is given, so the waste of two solutions differs by a
multiple of 1000. An absolute gap below 1000 therefore proves optimality.
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "cutting_stock_items.csv"
CAPACITIES = [4000, 5000, 6000, 7000, 8000]


def solve():
    with DATA.open() as file:
        items = [(int(row["length"]), int(row["count"])) for row in csv.DictReader(file)]
    states, arcs = [0], []
    for item, (length, count) in enumerate(items):
        for state in list(states):
            for copies in range(1, count + 1):
                target = state + copies * length
                if target > max(CAPACITIES):
                    break
                if target not in states:
                    states.append(target)
                arcs.append((state, target, item, copies))
    waste = [(state, min(c for c in CAPACITIES if c >= state) - state) for state in states if state]

    m = gp.Container()
    s = gp.Set(m, "s", records=states, description="states: length cut so far")
    k = gp.Set(m, "k", records=range(len(items)), description="item lengths")
    a = gp.Set(m, "a", records=range(len(arcs)), description="arcs")
    tail = gp.Set(m, "tail", domain=[a, s], records=[(n, arc[0]) for n, arc in enumerate(arcs)])
    head = gp.Set(m, "head", domain=[a, s], records=[(n, arc[1]) for n, arc in enumerate(arcs)])
    cuts = gp.Parameter(m, "cuts", domain=[a, k], records=[(n, arc[2], arc[3]) for n, arc in enumerate(arcs)])
    demand = gp.Parameter(m, "demand", domain=k, records=[(n, count) for n, (_, count) in enumerate(items)])
    price = gp.Parameter(m, "price", domain=s, records=waste)

    flow = gp.Variable(m, "flow", type="integer", domain=a)
    flow.up[a] = max(count for _, count in items)
    end = gp.Variable(m, "end", type="integer", domain=s, description="patterns that end in state s")
    end.up[s] = sum(count for _, count in items)
    balance = gp.Equation(m, "balance", domain=s)
    balance[s].where[gp.Ord(s) > 1] = gp.Sum(head[a, s], flow[a]) == gp.Sum(tail[a, s], flow[a]) + end[s]
    meet = gp.Equation(m, "meet", domain=k)
    meet[k] = gp.Sum(a, cuts[a, k] * flow[a]) == demand[k]
    model = gp.Model(
        m,
        "cutting",
        equations=[balance, meet],
        problem="MIP",
        sense="min",
        objective=gp.Sum(s.where[gp.Ord(s) > 1], price[s] * end[s]),
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=999, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
