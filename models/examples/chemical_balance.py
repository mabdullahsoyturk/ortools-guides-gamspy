"""Blend five fertilizers to get as close as possible to seven nutrient limits (chemical_balance_sat.py).

As upstream, contents are truncated to one decimal, quantities are integers in 1/1000 and the objective is the largest
shortfall in 1/10000.
"""

import math

import gamspy as gp

LIMITS = {"N_Total": 1944, "P2O5": 1166.4, "K2O": 1822.5, "CaO": 1458, "MgO": 486, "Fe": 9.7, "B": 2.4}
CONTENTS = {
    "A": [0, 0, 510, 540, 0, 0, 0],
    "B": [110, 0, 0, 0, 160, 0, 0],
    "C": [61, 149, 384, 0, 30, 1, 0.2],
    "D": [148, 70, 245, 0, 15, 1, 0.2],
    "E": [160, 158, 161, 0, 10, 1, 0.2],
}


def solve():
    most = {s: math.ceil(min(q * 1000 / v for v, q in zip(row, LIMITS.values()) if v)) for s, row in CONTENTS.items()}
    m = gp.Container()
    s = gp.Set(m, "s", records=list(CONTENTS), description="fertilizers")
    p = gp.Set(m, "p", records=list(LIMITS), description="nutrients")
    records = [(name, nutrient, int(v * 10)) for name, row in CONTENTS.items() for nutrient, v in zip(LIMITS, row)]
    content = gp.Parameter(m, "content", domain=[s, p], records=records)
    limit = gp.Parameter(m, "limit", domain=p, records=[(k, int(v * 10000)) for k, v in LIMITS.items()])
    x = gp.Variable(m, "x", type="integer", domain=s)
    x.up[s] = gp.Parameter(m, "most", domain=s, records=list(most.items()))[s]
    epsilon = gp.Variable(m, "epsilon", type="positive")

    amount = gp.Sum(s, content[s, p] * x[s])
    at_most = gp.Equation(m, "at_most", domain=p)
    at_most[p] = amount <= limit[p]
    at_least = gp.Equation(m, "at_least", domain=p)
    at_least[p] = amount >= limit[p] - epsilon
    model = gp.Model(m, "blend", equations=[at_most, at_least], problem="MIP", sense="min", objective=epsilon)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
