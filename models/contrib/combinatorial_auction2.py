"""Combinatorial auction: accept bids on bundles of items for the largest revenue (combinatorial_auction2.py)."""

import gamspy as gp

BIDS = {"bid0": (10, "AB"), "bid1": (20, "AC"), "bid2": (30, "BD"), "bid3": (40, "BCD"), "bid4": (14, "A")}


def solve():
    m = gp.Container()
    b = gp.Set(m, "b", records=list(BIDS), description="bids")
    i = gp.Set(m, "i", records=list("ABCD"), description="items")
    wants = gp.Set(m, "wants", domain=[b, i], records=[(k, item) for k, (_, items) in BIDS.items() for item in items])
    amount = gp.Parameter(m, "amount", domain=b, records=[(k, a) for k, (a, _) in BIDS.items()])
    x = gp.Variable(m, "x", type="binary", domain=b, description="1 if the bid is accepted")
    once = gp.Equation(m, "once", domain=i, description="every item is sold at most once")
    once[i] = gp.Sum(wants[b, i], x[b]) <= 1
    model = gp.Model(m, "auction", equations=[once], problem="MIP", sense="max", objective=gp.Sum(b, amount[b] * x[b]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    levels = x.toDict()
    return {"objective": model.objective_value, "x": [round(levels[k]) for k in BIDS]}


if __name__ == "__main__":
    print(solve())
