"""Pack items while leaving slack in as many bins as possible (binpacking_problem_sat.py)."""

import gamspy as gp

BIN_CAPACITY, SLACK_CAPACITY, NUM_BINS = 100, 20, 5
ITEMS = [(20, 6), (15, 6), (30, 4), (45, 3)]  # size, number of copies


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(ITEMS)), description="items")
    b = gp.Set(m, "b", records=range(NUM_BINS), description="bins")
    size = gp.Parameter(m, "size", domain=i, records=[(k, s) for k, (s, _) in enumerate(ITEMS)])
    copies = gp.Parameter(m, "copies", domain=i, records=[(k, n) for k, (_, n) in enumerate(ITEMS)])

    x = gp.Variable(m, "x", type="integer", domain=[i, b], description="copies of item i in bin b")
    x.up[i, b] = copies[i]
    load = gp.Variable(m, "load", type="positive", domain=b)
    load.up[b] = BIN_CAPACITY
    slack = gp.Variable(m, "slack", type="binary", domain=b, description="load is at most the safe capacity")
    safe = BIN_CAPACITY - SLACK_CAPACITY

    define_load = gp.Equation(m, "define_load", domain=b)
    define_load[b] = load[b] == gp.Sum(i, size[i] * x[i, b])
    place_all = gp.Equation(m, "place_all", domain=i)
    place_all[i] = gp.Sum(b, x[i, b]) == copies[i]
    if_slack = gp.Equation(m, "if_slack", domain=b)
    if_slack[b] = load[b] <= BIN_CAPACITY - SLACK_CAPACITY * slack[b]
    if_no_slack = gp.Equation(m, "if_no_slack", domain=b)
    if_no_slack[b] = load[b] >= (safe + 1) * (1 - slack[b])

    model = gp.Model(
        m,
        "packing",
        equations=[define_load, place_all, if_slack, if_no_slack],
        problem="MIP",
        sense="max",
        objective=gp.Sum(b, slack[b]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
