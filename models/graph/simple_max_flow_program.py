"""Maximum flow, example 6.4-2 of Taha's book, with a minimum cut (simple_max_flow_program.py).

The minimum cut is read from the marginals of the node balances: nodes whose marginal is 1 lie on the source side.
"""

import _flow
import gamspy as gp

TAILS = [0, 0, 0, 1, 1, 2, 2, 3, 3]
HEADS = [1, 2, 3, 2, 4, 3, 4, 2, 4]
CAPACITIES = [20, 30, 10, 40, 30, 10, 20, 5, 20]
SOURCE, SINK = "0", "4"


def solve():
    arcs = [(t, h, u, 0) for t, h, u in zip(TAILS, HEADS, CAPACITIES)]
    m, n, i, j, a, _, flow = _flow.network(arcs, range(5))
    total = gp.Variable(m, "total", type="free", description="flow from the source to the sink")
    balance = gp.Equation(m, "balance", domain=n)
    balance[i] = gp.Sum(a[j, i], flow[j, i]) - gp.Sum(a[i, j], flow[i, j]) == (
        -total.where[i.sameAs(SOURCE)] + total.where[i.sameAs(SINK)]
    )
    model = gp.Model(m, "max_flow", equations=[balance], problem="LP", sense="max", objective=total)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal

    price = balance.toDict("marginal")
    source_side = {node for node, value in price.items() if abs(value - price[SINK]) > 0.5}
    cut = sum(u for t, h, u, _ in arcs if str(t) in source_side and str(h) not in source_side)
    return {"objective": model.objective_value, "min_cut_capacity": cut}


if __name__ == "__main__":
    print(solve())
