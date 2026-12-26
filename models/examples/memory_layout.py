"""Memory blocks with fixed lifetimes that do not all fit, and how many do (memory_layout_and_infeasibility_sat.py).

Upstream also asks for an infeasible subset of the blocks with assumptions; see models/sat/assumptions_sample_sat.py
for that technique.
"""

import gamspy as gp

BLOCKS = [  # first and last time (both included), size
    *((1578, 1583, 43008), (1588, 1589, 11264), (1590, 1595, 43008), (1583, 1588, 47872)),
    *((1589, 1590, 22848), (1586, 1590, 22848), (1591, 1594, 43008)),
]
CAPACITY = 98304


def solve():
    ids = range(len(BLOCKS))
    m = gp.Container()
    b = gp.Set(m, "b", records=ids, description="memory blocks")
    i, j = gp.Alias(m, "i", b), gp.Alias(m, "j", b)
    size = gp.Parameter(m, "size", domain=b, records=[(k, BLOCKS[k][2]) for k in ids])
    pairs = [
        (p, q) for p in ids for q in ids if p < q and BLOCKS[p][0] <= BLOCKS[q][1] and BLOCKS[q][0] <= BLOCKS[p][1]
    ]
    together = gp.Set(m, "together", domain=[b, b], records=pairs, description="blocks that are alive at the same time")
    offset = gp.Variable(m, "offset", type="positive", domain=b)
    offset.up[b] = CAPACITY - size[b]
    below = gp.Variable(m, "below", type="binary", domain=[b, b], description="i lies below j")
    present = gp.Variable(m, "present", type="binary", domain=b)

    absent = 2 - present[i] - present[j]
    i_below = gp.Equation(m, "i_below", domain=[b, b])
    i_below[together[i, j]] = offset[i] + size[i] <= offset[j] + CAPACITY * (1 - below[i, j] + absent)
    j_below = gp.Equation(m, "j_below", domain=[b, b])
    j_below[together[i, j]] = offset[j] + size[j] <= offset[i] + CAPACITY * (below[i, j] + absent)
    everything = gp.Equation(m, "everything")
    everything[...] = gp.Sum(b, present[b]) == len(BLOCKS)

    hard = gp.Model(m, "hard", equations=[i_below, j_below, everything], problem="MIP", sense="feasibility")
    hard.solve()
    assert hard.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible)
    soft = gp.Model(
        m, "soft", equations=[i_below, j_below], problem="MIP", sense="max", objective=gp.Sum(b, present[b])
    )
    soft.solve(options=gp.Options(relative_optimality_gap=0))
    assert soft.status == gp.ModelStatus.OptimalGlobal
    return {"all_blocks": "INFEASIBLE", "objective": soft.objective_value}


if __name__ == "__main__":
    print(solve())
