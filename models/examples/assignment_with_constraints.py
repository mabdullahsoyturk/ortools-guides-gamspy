"""Assign tasks of different sizes to workers, with allowed pairs per group (assignment_with_constraints_sat.py).

In every group of four workers exactly one of five pairs works. A worker can do several tasks up to a total size of 15.
"""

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
SIZES, CAPACITY = [10, 7, 3, 12, 15, 4], 15
PAIRS = [
    [(2, 3), (1, 3), (1, 2), (0, 1), (0, 2)],
    [(6, 7), (5, 7), (5, 6), (4, 5), (4, 7)],
    [(10, 11), (9, 11), (9, 10), (8, 10), (8, 11)],
]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(COSTS)), description="workers")
    j = gp.Set(m, "j", records=[f"task{k}" for k in range(len(SIZES))], description="tasks")
    g = gp.Set(m, "g", records=[f"group{k}" for k in range(len(PAIRS))], description="groups of workers")
    p = gp.Set(m, "p", records=[f"pair{k}" for k in range(5)], description="allowed pairs")
    members = [(f"group{a}", f"pair{b}", w) for a, row in enumerate(PAIRS) for b, pair in enumerate(row) for w in pair]
    member = gp.Set(m, "member", domain=[g, p, i], records=members)
    records = [(a, f"task{b}", v) for a, row in enumerate(COSTS) for b, v in enumerate(row)]
    cost = gp.Parameter(m, "cost", domain=[i, j], records=records)
    size = gp.Parameter(m, "size", domain=j, records=[(f"task{k}", v) for k, v in enumerate(SIZES)])
    x = gp.Variable(m, "x", type="binary", domain=[i, j])
    chosen = gp.Variable(m, "chosen", type="binary", domain=[g, p], description="pair that works")

    done = gp.Equation(m, "done", domain=j)
    done[j] = gp.Sum(i, x[i, j]) >= 1
    one_pair = gp.Equation(m, "one_pair", domain=g)
    one_pair[g] = gp.Sum(p, chosen[g, p]) == 1
    works = gp.Sum(member[g, p, i], chosen[g, p])
    capacity = gp.Equation(m, "capacity", domain=i)
    capacity[i] = gp.Sum(j, size[j] * x[i, j]) <= CAPACITY * works
    busy = gp.Equation(m, "busy", domain=i, description="a working worker has at least one task")
    busy[i] = gp.Sum(j, x[i, j]) >= works

    objective = gp.Sum([i, j], cost[i, j] * x[i, j])
    model = gp.Model(m, "assignment", equations=m.getEquations(), problem="MIP", sense="min", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
