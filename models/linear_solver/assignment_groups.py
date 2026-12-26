"""Assignment where only certain pairs of workers may be used (assignment_groups_mip.py, assignment_groups_sat.py)."""

import _assignment
import gamspy as gp

COSTS = [
    [90, 76, 75, 70, 50, 74],
    [35, 85, 55, 65, 48, 101],
    [125, 95, 90, 105, 59, 120],
    [45, 110, 95, 115, 104, 83],
    [60, 105, 80, 75, 59, 62],
    [45, 65, 110, 95, 47, 31],
    [38, 51, 107, 41, 69, 99],
    [47, 85, 57, 71, 92, 77],
    [39, 63, 97, 49, 118, 56],
    [47, 101, 71, 60, 88, 109],
    [17, 39, 103, 64, 61, 92],
    [101, 45, 83, 59, 92, 27],
]
GROUPS = {  # allowed pairs among workers 0-3, 4-7 and 8-11
    "group1": [(2, 3), (1, 3), (1, 2), (0, 1), (0, 2)],
    "group2": [(6, 7), (5, 7), (5, 6), (4, 5), (4, 7)],
    "group3": [(10, 11), (9, 11), (9, 10), (8, 10), (8, 11)],
}


def solve():
    m, w, t, x, one_worker, cost = _assignment.build(COSTS)
    one_task = _assignment.at_most_one_task(m, w, t, x)

    g = gp.Set(m, "g", records=list(GROUPS), description="groups of workers")
    p = gp.Set(m, "p", records=range(5), description="allowed pairs of a group")
    member = gp.Set(
        m,
        "member",
        domain=[g, p, w],
        records=[(k, n, i) for k, pairs in GROUPS.items() for n, pair in enumerate(pairs) for i in pair],
        description="worker w belongs to pair p of group g",
    )
    chosen = gp.Variable(m, "chosen", type="binary", domain=[g, p], description="pair p of group g works")
    one_pair = gp.Equation(m, "one_pair", domain=g)
    one_pair[g] = gp.Sum(p, chosen[g, p]) == 1
    works = gp.Equation(m, "works", domain=w, description="a worker has a task exactly when a chosen pair contains it")
    works[w] = gp.Sum(t, x[w, t]) == gp.Sum(member[g, p, w], chosen[g, p])

    objective = _assignment.solve(m, [one_worker, one_task, one_pair, works], cost)
    return {"objective": objective, "assignment": _assignment.pairs(x)}


if __name__ == "__main__":
    print(solve())
