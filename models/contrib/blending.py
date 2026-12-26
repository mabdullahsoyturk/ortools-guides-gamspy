"""Blend metals, raw materials, scrap and ingots into an alloy at least cost (blending.py).

Ingots are bought in whole numbers; all other amounts are continuous.
"""

import gamspy as gp

ALLOY = 71
METALS = ["m0", "m1", "m2"]
METAL_COST = [22, 10, 13]
SHARE = [(0.05, 0.10), (0.30, 0.40), (0.60, 0.80)]  # least and largest share of each metal in the alloy
# source: (cost, share of each metal)
SOURCES = {
    "raw0": (6, [0.20, 0.05, 0.05]),
    "raw1": (5, [0.01, 0, 0.30]),
    "scrap0": (7, [0, 0.60, 0.40]),
    "scrap1": (8, [0.01, 0, 0.70]),
    "ingot0": (9, [0.10, 0.45, 0.45]),
}


def solve():
    m = gp.Container()
    j = gp.Set(m, "j", records=METALS, description="metals")
    s = gp.Set(m, "s", records=list(SOURCES), description="raw materials, scrap and ingots")
    ingot = gp.Set(m, "ingot", domain=s, records=["ingot0"])
    metal_cost = gp.Parameter(m, "metal_cost", domain=j, records=list(zip(METALS, METAL_COST)))
    cost = gp.Parameter(m, "cost", domain=s, records=[(k, c) for k, (c, _) in SOURCES.items()])
    content = gp.Parameter(
        m, "content", domain=[j, s], records=[(a, k, v) for k, (_, row) in SOURCES.items() for a, v in zip(METALS, row)]
    )
    low = gp.Parameter(m, "low", domain=j, records=[(a, v) for a, (v, _) in zip(METALS, SHARE)])
    high = gp.Parameter(m, "high", domain=j, records=[(a, v) for a, (_, v) in zip(METALS, SHARE)])

    pure = gp.Variable(m, "pure", type="positive", domain=j, description="pure metal bought")
    use = gp.Variable(m, "use", type="positive", domain=s, description="amount of each source")
    number = gp.Variable(m, "number", type="integer", domain=s, description="number of ingots")
    metal = gp.Variable(m, "metal", domain=j, description="metal in the alloy")
    metal.lo[j] = low[j] * ALLOY
    metal.up[j] = high[j] * ALLOY

    whole = gp.Equation(m, "whole", domain=s)
    whole[ingot[s]] = use[s] == number[s]
    mix = gp.Equation(m, "mix", domain=j)
    mix[j] = metal[j] == pure[j] + gp.Sum(s, content[j, s] * use[s])
    weight = gp.Equation(m, "weight")
    weight[...] = gp.Sum(j, metal[j]) == ALLOY
    model = gp.Model(
        m,
        "blending",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=gp.Sum(j, metal_cost[j] * pure[j]) + gp.Sum(s, cost[s] * use[s]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": model.objective_value,
        "pure": pure.toDict(),
        "use": use.toDict(),
        "metal": metal.toDict(),
    }


if __name__ == "__main__":
    print(solve())
