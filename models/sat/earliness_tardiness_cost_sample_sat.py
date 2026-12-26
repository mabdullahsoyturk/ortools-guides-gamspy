"""Convex piecewise linear earliness and tardiness cost (earliness_tardiness_cost_sample_sat.py).

The cost equals max(8 (5 - x), 0, 12 (x - 15)) for x = 0..20. As upstream, the equality is modelled and all
solutions [x, cost] are enumerated. A binary per segment marks one that attains the maximum.
"""

import _pool
import gamspy as gp

SLOPE = {"early": -8, "on_time": 0, "late": 12}
INTERCEPT = {"early": 40, "on_time": 0, "late": -180}
BIG_M = 1000


def solve():
    m = gp.Container()
    s = gp.Set(m, "s", records=list(SLOPE), description="segments")
    slope = gp.Parameter(m, "slope", domain=s, records=list(SLOPE.items()))
    intercept = gp.Parameter(m, "intercept", domain=s, records=list(INTERCEPT.items()))
    x = gp.Variable(m, "x", type="integer")
    x.up = 20
    cost = gp.Variable(m, "cost", type="positive")
    active = gp.Variable(m, "active", type="binary", domain=s, description="segment s attains the maximum")

    above = gp.Equation(m, "above", domain=s)
    above[s] = cost >= slope[s] * x + intercept[s]
    attained = gp.Equation(m, "attained", domain=s)
    attained[s] = cost <= slope[s] * x + intercept[s] + BIG_M * (1 - active[s])
    one_segment = gp.Equation(m, "one_segment")
    one_segment[...] = gp.Sum(s, active[s]) == 1

    model = gp.Model(m, "piecewise", equations=[above, attained, one_segment], problem="MIP", sense="feasibility")
    return {"solutions": sorted(list(s) for s in _pool.enumerate_solutions(model, x, cost))}


if __name__ == "__main__":
    print(solve())
