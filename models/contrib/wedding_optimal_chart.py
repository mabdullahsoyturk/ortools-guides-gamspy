"""Seat 17 wedding guests at five tables so that connected guests share a table (wedding_optimal_chart.py).

In this version each table needs one pair of guests who know each other; examples/wedding_optimal_chart.py demands an
acquaintance for every guest. Upstream numbers the tables. They are identical, so the model selects five groups out of
all groups of at most four guests that contain such a pair.
"""

from itertools import combinations

import gamspy as gp

TABLES, SEATS, BRIDE, GUESTS = 5, 4, 9, 17
CLOSE = {(0, 1): 50, (2, 3): 50, (4, 5): 50, (6, 7): 50, (9, 10): 50, (2, 8): 10}


def connection(a, b):
    """The first nine guests are on the bride's side; guests of the same side know each other."""
    return CLOSE.get((a, b), 1 if (a < BRIDE) == (b < BRIDE) else 0)


def solve():
    m = gp.Container()
    groups = [group for size in range(2, SEATS + 1) for group in combinations(range(GUESTS), size)]
    scores = [sum(connection(a, b) for a, b in combinations(group, 2)) for group in groups]
    rows = [(f"group{k}", group, score) for k, (group, score) in enumerate(zip(groups, scores)) if score]
    g = gp.Set(m, "g", records=[name for name, _, _ in rows], description="possible tables")
    p = gp.Set(m, "p", records=[f"guest{k}" for k in range(GUESTS)], description="guests")
    member = gp.Set(m, "member", domain=[g, p], records=[(name, f"guest{a}") for name, group, _ in rows for a in group])
    score = gp.Parameter(m, "score", domain=g, records=[(name, value) for name, _, value in rows])
    chosen = gp.Variable(m, "chosen", type="binary", domain=g)
    seated = gp.Equation(m, "seated", domain=p)
    seated[p] = gp.Sum(member[g, p], chosen[g]) == 1
    all_tables = gp.Equation(m, "all_tables")
    all_tables[...] = gp.Sum(g, chosen[g]) == TABLES
    total = gp.Sum(g, score[g] * chosen[g])
    model = gp.Model(m, "wedding", equations=[seated, all_tables], problem="MIP", sense="max", objective=total)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
