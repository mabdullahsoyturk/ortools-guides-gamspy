"""Seat wedding guests so that connected guests share a table (wedding_optimal_chart_sat.py).

Upstream assigns guests to numbered tables and links pairs of guests. The tables are identical, so here the model
selects groups out of all groups of at most four guests in which everybody knows somebody (set partitioning).
"""

from itertools import combinations

import gamspy as gp

TABLES, SEATS, BRIDE, GUESTS = 5, 4, 9, 17
CLOSE = {(0, 1): 50, (2, 3): 50, (4, 5): 50, (6, 7): 50, (9, 10): 50, (2, 8): 10}


def connection(a, b):
    """The first nine guests are on the bride's side; guests of the same side know each other."""
    return CLOSE.get((a, b), 1 if (a < BRIDE) == (b < BRIDE) else 0)


def solve():
    groups = [
        group
        for size in range(2, SEATS + 1)
        for group in combinations(range(GUESTS), size)
        if all(any(a != b and connection(min(a, b), max(a, b)) for b in group) for a in group)
    ]
    m = gp.Container()
    g = gp.Set(m, "g", records=[f"group{k}" for k in range(len(groups))], description="possible tables")
    p = gp.Set(m, "p", records=[f"guest{k}" for k in range(GUESTS)], description="guests")
    member = gp.Set(
        m, "member", domain=[g, p], records=[(f"group{k}", f"guest{a}") for k, x in enumerate(groups) for a in x]
    )
    scores = [(f"group{k}", sum(connection(a, b) for a, b in combinations(x, 2))) for k, x in enumerate(groups)]
    score = gp.Parameter(m, "score", domain=g, records=scores)
    chosen = gp.Variable(m, "chosen", type="binary", domain=g)
    seated = gp.Equation(m, "seated", domain=p)
    seated[p] = gp.Sum(member[g, p], chosen[g]) == 1
    enough_tables = gp.Equation(m, "enough_tables")
    enough_tables[...] = gp.Sum(g, chosen[g]) <= TABLES
    model = gp.Model(
        m,
        "wedding",
        equations=[seated, enough_tables],
        problem="MIP",
        sense="max",
        objective=gp.Sum(g, score[g] * chosen[g]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
