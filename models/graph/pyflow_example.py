"""A maximum flow and an assignment as minimum cost flow (pyflow_example.py)."""

import _flow
import gamspy as gp

TAILS = [0, 0, 0, 0, 1, 2, 3, 3, 4]
HEADS = [1, 2, 3, 4, 3, 4, 4, 5, 5]
CAPACITIES = [5, 8, 5, 3, 4, 5, 6, 6, 4]
SOURCE, SINK = "0", "5"
COSTS = [[90, 75, 75, 80], [35, 85, 55, 65], [125, 95, 90, 105], [45, 110, 95, 115]]


def maximum_flow():
    arcs = [(t, h, u, 0) for t, h, u in zip(TAILS, HEADS, CAPACITIES)]
    m, n, i, j, a, _, flow = _flow.network(arcs, range(6))
    balance = gp.Equation(m, "balance", domain=n)
    balance[i].where[~i.sameAs(SOURCE) & ~i.sameAs(SINK)] = gp.Sum(a[i, j], flow[i, j]) == gp.Sum(a[j, i], flow[j, i])
    outflow = gp.Sum(a[SOURCE, j], flow[SOURCE, j])
    model = gp.Model(m, "max_flow", equations=[balance], problem="LP", sense="max", objective=outflow)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def assignment():
    arcs = [(f"s{a}", f"t{b}", 1, cost) for a, row in enumerate(COSTS) for b, cost in enumerate(row)]
    supplies = {f"s{k}": 1 for k in range(4)} | {f"t{k}": -1 for k in range(4)}
    return _flow.min_cost_flow(arcs, supplies)[0]


def solve():
    return {"max_flow": maximum_flow(), "min_cost": assignment()}


if __name__ == "__main__":
    print(solve())
