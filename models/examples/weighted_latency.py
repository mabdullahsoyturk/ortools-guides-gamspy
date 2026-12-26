"""Visit 12 points so that the profit-weighted arrival time is minimal (weighted_latency_problem_sat.py).

Position-indexed model: x[k, i, j] = 1 if the k-th move goes from i to j. The random instance upstream (seed 0) is
stored in data/.
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "weighted_latency.csv"


def solve():
    with DATA.open() as file:
        points = [(int(row["x"]), int(row["y"]), int(row["profit"])) for row in csv.DictReader(file)]
    size = len(points)
    total_profit = sum(p for _, _, p in points)
    m = gp.Container()
    n = gp.Set(m, "n", records=range(size), description="points, 0 is the start")
    c = gp.Set(m, "c", domain=n, records=range(1, size), description="points to visit")
    i, j = gp.Alias(m, "i", n), gp.Alias(m, "j", n)
    k = gp.Set(m, "k", records=[f"move{q}" for q in range(1, size)], description="moves")
    records = [(a, b, abs(p[0] - q[0]) + abs(p[1] - q[1])) for a, p in enumerate(points) for b, q in enumerate(points)]
    distance = gp.Parameter(m, "distance", domain=[n, n], records=records)
    profit = gp.Parameter(m, "profit", domain=n, records=[(a, p[2] / total_profit) for a, p in enumerate(points)])
    arc = gp.Set(m, "arc", domain=[k, n, n], description="possible moves")
    arc[k, i, j] = c[j] & ~i.sameAs(j) & (((gp.Ord(k) == 1) & (gp.Ord(i) == 1)) | ((gp.Ord(k) > 1) & c[i]))
    x = gp.Variable(m, "x", type="binary", domain=[k, n, n])
    # Move k is paid for by all profits that are not yet collected when it starts.
    left = gp.Variable(m, "left", type="positive", domain=[k, n, n], description="open profit during a used move")

    visit = gp.Equation(m, "visit", domain=n)
    visit[c] = gp.Sum(arc[k, i, c], x[k, i, c]) == 1
    start = gp.Equation(m, "start")
    start[...] = gp.Sum(arc["move1", i, j], x["move1", i, j]) == 1
    connect = gp.Equation(m, "connect", domain=[k, n])
    connect[k, c].where[gp.Ord(k) < gp.Card(k)] = gp.Sum(arc[k, i, c], x[k, i, c]) == gp.Sum(
        arc[k.lead(1), c, j], x[k.lead(1), c, j]
    )
    all_open = gp.Equation(m, "all_open")
    all_open[...] = gp.Sum(arc["move1", i, j], left["move1", i, j]) == 1
    collect = gp.Equation(m, "collect", domain=[k, n])
    collect[k, c].where[gp.Ord(k) < gp.Card(k)] = gp.Sum(
        arc[k, i, c], left[k, i, c] - profit[c] * x[k, i, c]
    ) == gp.Sum(arc[k.lead(1), c, j], left[k.lead(1), c, j])
    used = gp.Equation(m, "used", domain=[k, n, n])
    used[arc[k, i, j]] = left[k, i, j] <= (1 - profit[i]) * x[k, i, j]
    needed = gp.Equation(m, "needed", domain=[k, n, n])
    needed[arc[k, i, j]] = left[k, i, j] >= profit[j] * x[k, i, j]
    model = gp.Model(
        m,
        "latency",
        equations=[visit, start, connect, all_open, collect, used, needed],
        problem="MIP",
        sense="min",
        objective=gp.Sum(arc[k, i, j], distance[i, j] * left[k, i, j]),
    )
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=1e-7, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
