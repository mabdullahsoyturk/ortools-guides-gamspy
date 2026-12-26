"""Network data and the minimum cost flow LP shared by the graph samples."""

import gamspy as gp


def network(arcs, nodes):
    """`arcs` is a list of (tail, head, capacity, unit cost). Return the container, sets and parameters."""
    m = gp.Container()
    n = gp.Set(m, "n", records=nodes, description="nodes")
    i, j = gp.Alias(m, "i", n), gp.Alias(m, "j", n)
    a = gp.Set(m, "a", domain=[n, n], records=[(t, h) for t, h, *_ in arcs], description="arcs")
    capacity = gp.Parameter(m, "capacity", domain=[n, n], records=[(t, h, u) for t, h, u, _ in arcs])
    cost = gp.Parameter(m, "cost", domain=[n, n], records=[(t, h, c) for t, h, _, c in arcs])
    flow = gp.Variable(m, "flow", type="positive", domain=[n, n])
    flow.up[a[i, j]] = capacity[i, j]
    return m, n, i, j, a, cost, flow


def min_cost_flow(arcs, supplies):
    """`supplies` maps nodes to supply (positive) or demand (negative)."""
    m, n, i, j, a, cost, flow = network(arcs, list(supplies))
    supply = gp.Parameter(m, "supply", domain=n, records=list(supplies.items()))
    balance = gp.Equation(m, "balance", domain=n, description="outflow minus inflow equals supply")
    balance[i] = gp.Sum(a[i, j], flow[i, j]) - gp.Sum(a[j, i], flow[j, i]) == supply[i]
    model = gp.Model(
        m,
        "min_cost_flow",
        equations=[balance],
        problem="LP",
        sense="min",
        objective=gp.Sum(a[i, j], cost[i, j] * flow[i, j]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value, {arc: level for arc, level in flow.toDict().items() if level > 1e-9}
