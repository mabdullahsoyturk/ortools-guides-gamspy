"""Make pasta inside or buy it outside to meet demand at least cost, with reduced costs (production.py)."""

import gamspy as gp

PRODUCTS = ["kluski", "capellini", "fettucine"]
CAPACITY = {"flour": 20, "eggs": 40}
CONSUMPTION = {"kluski": (0.5, 0.2), "capellini": (0.4, 0.4), "fettucine": (0.3, 0.6)}
DEMAND = [100, 200, 300]
INSIDE_COST = [0.6, 0.8, 0.3]
OUTSIDE_COST = [0.8, 0.9, 0.4]


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=PRODUCTS, description="products")
    r = gp.Set(m, "r", records=list(CAPACITY), description="resources")
    capacity = gp.Parameter(m, "capacity", domain=r, records=list(CAPACITY.items()))
    consumption = gp.Parameter(
        m,
        "consumption",
        domain=[p, r],
        records=[(k, s, v) for k, row in CONSUMPTION.items() for s, v in zip(CAPACITY, row)],
    )
    demand = gp.Parameter(m, "demand", domain=p, records=list(zip(PRODUCTS, DEMAND)))
    inside_cost = gp.Parameter(m, "inside_cost", domain=p, records=list(zip(PRODUCTS, INSIDE_COST)))
    outside_cost = gp.Parameter(m, "outside_cost", domain=p, records=list(zip(PRODUCTS, OUTSIDE_COST)))
    inside = gp.Variable(m, "inside", type="positive", domain=p)
    outside = gp.Variable(m, "outside", type="positive", domain=p)
    inside.up[p] = 10000
    outside.up[p] = 10000
    limit = gp.Equation(m, "limit", domain=r)
    limit[r] = gp.Sum(p, consumption[p, r] * inside[p]) <= capacity[r]
    meet = gp.Equation(m, "meet", domain=p)
    meet[p] = inside[p] + outside[p] >= demand[p]
    model = gp.Model(
        m,
        "production",
        equations=[limit, meet],
        problem="LP",
        sense="min",
        objective=gp.Sum(p, inside_cost[p] * inside[p] + outside_cost[p] * outside[p]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": model.objective_value,
        "inside": inside.toDict(),
        "outside": outside.toDict(),
        "inside_reduced_cost": inside.toDict("marginal"),
        "outside_reduced_cost": outside.toDict("marginal"),
    }


if __name__ == "__main__":
    print(solve())
