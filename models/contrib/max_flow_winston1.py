"""Maximum flow through a pipeline network with a return arc from the sink to the source (max_flow_winston1.py)."""

import gamspy as gp

# (tail, head): capacity; the last arc returns the flow to the source
CAPACITY = {(1, 2): 2, (1, 3): 3, (2, 3): 3, (2, 4): 4, (3, 5): 2, (4, 5): 1, (5, 1): 100}


def solve():
    m = gp.Container()
    n = gp.Set(m, "n", records=range(1, 6), description="nodes")
    i, j = gp.Alias(m, "i", n), gp.Alias(m, "j", n)
    arc = gp.Set(m, "arc", domain=[n, n], records=list(CAPACITY))
    capacity = gp.Parameter(m, "capacity", domain=[n, n], records=[(*a, u) for a, u in CAPACITY.items()])
    flow = gp.Variable(m, "flow", type="positive", domain=[n, n])
    flow.up[arc[i, j]] = capacity[i, j]
    z = gp.Variable(m, "z", type="free", description="flow through the return arc")
    through = gp.Equation(m, "through")
    through[...] = z == flow["5", "1"]
    balance = gp.Equation(m, "balance", domain=n, description="inflow equals outflow")
    balance[n] = gp.Sum(arc[i, n], flow[i, n]) == gp.Sum(arc[n, j], flow[n, j])
    model = gp.Model(m, "max_flow", equations=[through, balance], problem="LP", sense="max", objective=z)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": model.objective_value,
        "flow": {a: level for a, level in flow.toDict().items() if level > 1e-9},
    }


if __name__ == "__main__":
    print(solve())
