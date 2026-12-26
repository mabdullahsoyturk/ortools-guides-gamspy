"""Quadratic unconstrained binary optimization (qubo_sat.py).

Every product of two binaries is replaced by a variable with linear bounds, as upstream. Only the bounds that matter for
the sign of the coefficient are written. The instance is the part of the first 40 of 75 variables, because CP-SAT does
not prove the optimum of the full one.
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "qubo.csv"
SIZE = 40


def solve():
    with DATA.open() as file:
        entries = [(int(row["i"]), int(row["j"]), float(row["value"])) for row in csv.DictReader(file)]
    entries = [(i, j, value) for i, j, value in entries if max(i, j) < SIZE]
    m = gp.Container()
    n = gp.Set(m, "n", records=range(max(j for _, j, _ in entries) + 1), description="variables")
    i, j = gp.Alias(m, "i", n), gp.Alias(m, "j", n)
    linear = gp.Parameter(m, "linear", domain=n, records=[(a, v) for a, b, v in entries if a == b])
    product = gp.Parameter(m, "product", domain=[n, n], records=[(a, b, v) for a, b, v in entries if a != b])
    x = gp.Variable(m, "x", type="binary", domain=n)
    both = gp.Variable(m, "both", type="positive", domain=[n, n], description="x[i] * x[j]")

    at_least = gp.Equation(m, "at_least", domain=[n, n])
    at_least[i, j].where[product[i, j] > 0] = both[i, j] >= x[i] + x[j] - 1
    first = gp.Equation(m, "first", domain=[n, n])
    first[i, j].where[product[i, j] < 0] = both[i, j] <= x[i]
    second = gp.Equation(m, "second", domain=[n, n])
    second[i, j].where[product[i, j] < 0] = both[i, j] <= x[j]
    model = gp.Model(
        m,
        "qubo",
        equations=[at_least, first, second],
        problem="MIP",
        sense="min",
        objective=gp.Sum(n, linear[n] * x[n])
        + gp.Sum(gp.Domain(i, j).where[product[i, j] != 0], product[i, j] * both[i, j]),
    )
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=1e-7, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
