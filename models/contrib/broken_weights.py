"""Break a 40 kg stone into four pieces that weigh every load from 1 to 40 kg on a scale (broken_weights.py).

The product of a weight and its side of the scale (-1, 0 or 1) is linearized with one variable per side.
"""

import gamspy as gp

TOTAL, PIECES = 40, 4


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{n}" for n in range(1, TOTAL + 1)], description="loads")
    j = gp.Set(m, "j", records=[f"j{n}" for n in range(1, PIECES + 1)], description="pieces")
    s = gp.Set(m, "s", records=["left", "right"], description="sides of the scale")
    sign = gp.Parameter(m, "sign", domain=s, records=[("left", -1), ("right", 1)])
    weight = gp.Variable(m, "weight", type="integer", domain=j)
    weight.lo[j] = 1
    weight.up[j] = TOTAL
    x = gp.Variable(m, "x", type="binary", domain=[i, j, s], description="piece j is on side s for load i")
    y = gp.Variable(m, "y", type="positive", domain=[i, j, s], description="weight of piece j on side s for load i")

    increasing = gp.Equation(m, "increasing", domain=j)
    increasing[j].where[~j.last] = weight[j] <= weight[j.lead(1)] - 1
    total = gp.Equation(m, "total")
    total[...] = gp.Sum(j, weight[j]) == TOTAL
    one_side = gp.Equation(m, "one_side", domain=[i, j])
    one_side[i, j] = gp.Sum(s, x[i, j, s]) <= 1
    balance = gp.Equation(m, "balance", domain=i)
    balance[i] = gp.Sum([j, s], sign[s] * y[i, j, s]) == gp.Ord(i)
    only_used = gp.Equation(m, "only_used", domain=[i, j, s])
    only_used[i, j, s] = y[i, j, s] <= TOTAL * x[i, j, s]
    at_most = gp.Equation(m, "at_most", domain=[i, j])
    at_most[i, j] = gp.Sum(s, y[i, j, s]) <= weight[j]
    at_least = gp.Equation(m, "at_least", domain=[i, j])
    at_least[i, j] = gp.Sum(s, y[i, j, s]) >= weight[j] - TOTAL * (1 - gp.Sum(s, x[i, j, s]))
    model = gp.Model(
        m,
        "broken",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=gp.Sum(j.where[j.last], weight[j]),
    )
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, threads=4, time_limit=300))
    assert model.status == gp.ModelStatus.OptimalGlobal
    weights = [round(w) for w in weight.toDense()]
    side = x.toDense().round().astype(int)
    for n, (left, right) in enumerate(side.transpose(0, 2, 1), start=1):
        assert sum(w * (b - a) for w, a, b in zip(weights, left, right)) == n
    return {"objective": model.objective_value, "weights": weights}


if __name__ == "__main__":
    print(solve())
