"""Cluster 40 cities into four groups of ten with minimal total distance inside the groups (clustering_sat.py)."""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "city_distances.csv"
GROUPS = 4


def solve():
    with DATA.open() as file:
        distance = [[int(v) for v in row] for row in csv.reader(file)]
    size = len(distance)
    m = gp.Container()
    n = gp.Set(m, "n", records=range(size), description="cities")
    i, j, k = (gp.Alias(m, name, n) for name in "ijk")
    pair = gp.Set(m, "pair", domain=[n, n], description="unordered pairs, i < j")
    pair[i, j] = gp.Ord(i) < gp.Ord(j)
    records = [(a, b, distance[a][b] + distance[b][a]) for a in range(size) for b in range(a + 1, size)]
    d = gp.Parameter(m, "d", domain=[n, n], records=records, description="distance in both directions")
    same = gp.Variable(m, "same", type="binary", domain=[n, n], description="i and j are in the same group")

    members = gp.Equation(m, "members", domain=n)
    members[n] = gp.Sum(pair[n, j], same[n, j]) + gp.Sum(pair[i, n], same[i, n]) == size // GROUPS - 1
    # If two pairs of a triple are in the same group, so is the third pair.
    triple = gp.Set(m, "triple", domain=[n, n, n])
    triple[i, j, k] = pair[i, j] & pair[j, k]
    first = gp.Equation(m, "first", domain=[n, n, n])
    first[triple[i, j, k]] = same[i, j] + same[j, k] - same[i, k] <= 1
    second = gp.Equation(m, "second", domain=[n, n, n])
    second[triple[i, j, k]] = same[i, j] + same[i, k] - same[j, k] <= 1
    third = gp.Equation(m, "third", domain=[n, n, n])
    third[triple[i, j, k]] = same[i, k] + same[j, k] - same[i, j] <= 1

    model = gp.Model(
        m,
        "clustering",
        equations=[members, first, second, third],
        problem="MIP",
        sense="min",
        objective=gp.Sum(pair[i, j], d[i, j] * same[i, j]),
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
