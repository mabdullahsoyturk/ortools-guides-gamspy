"""P-median problem: open two warehouses and serve every customer from one of them (p_median.py).

The script gives the variable `open` the domain {0, 1, 2} instead of {0, 1}. That also admits a single warehouse with
value 2, which is never better than two different ones, so the binary variable used here has the same optimum.
"""

import gamspy as gp

P = 2
DEMAND = {"Albert": 100, "Bob": 80, "Chris": 80, "Daniel": 70}
WAREHOUSES = ["Santa_Clara", "San_Jose", "Berkeley"]
DISTANCE = {"Albert": [2, 10, 50], "Bob": [2, 10, 52], "Chris": [50, 60, 3], "Daniel": [40, 60, 1]}


def solve():
    m = gp.Container()
    c = gp.Set(m, "c", records=list(DEMAND), description="customers")
    w = gp.Set(m, "w", records=WAREHOUSES, description="warehouses")
    demand = gp.Parameter(m, "demand", domain=c, records=list(DEMAND.items()))
    distance = gp.Parameter(
        m,
        "distance",
        domain=[c, w],
        records=[(a, b, d) for a, row in DISTANCE.items() for b, d in zip(WAREHOUSES, row)],
    )
    is_open = gp.Variable(m, "is_open", type="binary", domain=w)
    ship = gp.Variable(m, "ship", type="binary", domain=[c, w], description="customer c is served from w")
    served = gp.Equation(m, "served", domain=c)
    served[c] = gp.Sum(w, ship[c, w]) == 1
    number = gp.Equation(m, "number")
    number[...] = gp.Sum(w, is_open[w]) == P
    only_open = gp.Equation(m, "only_open", domain=[c, w])
    only_open[c, w] = ship[c, w] <= is_open[w]
    model = gp.Model(
        m,
        "p_median",
        equations=[served, number, only_open],
        problem="MIP",
        sense="min",
        objective=gp.Sum([c, w], demand[c] * distance[c, w] * ship[c, w]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "open": [round(level) for level in is_open.toDict().values()]}


if __name__ == "__main__":
    print(solve())
