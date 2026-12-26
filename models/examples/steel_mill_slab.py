"""Cut coloured orders from steel slabs with the least loss (steel_mill_slab_sat.py).

A slab holds orders of at most two colours and has one of the available capacities. Upstream offers three CP-SAT models
of the same problem; this is the assignment model. The instance is the smallest one of the sample (`--problem=3`), the
default instance is not proven optimal within ten minutes by the sample.
"""

import gamspy as gp

SLABS, CAPACITIES, MAX_COLORS = 10, [0, 17, 44], 2
ORDERS = [(4, 1), (22, 2), (9, 3), (5, 4), (8, 5), (3, 6), (3, 4), (4, 7), (7, 4), (7, 8), (3, 6)]  # width, colour


def solve():
    m = gp.Container()
    o = gp.Set(m, "o", records=[f"order{k}" for k in range(len(ORDERS))], description="orders")
    s = gp.Set(m, "s", records=[f"slab{k}" for k in range(SLABS)], description="slabs")
    c = gp.Set(m, "c", records=sorted({f"color{color}" for _, color in ORDERS}), description="colours")
    k = gp.Set(m, "k", records=[f"size{v}" for v in CAPACITIES], description="capacities")
    has = gp.Set(m, "has", domain=[o, c], records=[(f"order{n}", f"color{v}") for n, (_, v) in enumerate(ORDERS)])
    width = gp.Parameter(m, "width", domain=o, records=[(f"order{n}", w) for n, (w, _) in enumerate(ORDERS)])
    capacity = gp.Parameter(m, "capacity", domain=k, records=[(f"size{v}", v) for v in CAPACITIES])

    assign = gp.Variable(m, "assign", type="binary", domain=[o, s])
    color = gp.Variable(m, "color", type="binary", domain=[c, s], description="slab holds an order of the colour")
    size = gp.Variable(m, "size", type="binary", domain=[k, s], description="slab has the capacity")
    once = gp.Equation(m, "once", domain=o)
    once[o] = gp.Sum(s, assign[o, s]) == 1
    one_size = gp.Equation(m, "one_size", domain=s)
    one_size[s] = gp.Sum(k, size[k, s]) == 1
    fits = gp.Equation(m, "fits", domain=s)
    fits[s] = gp.Sum(o, width[o] * assign[o, s]) <= gp.Sum(k, capacity[k] * size[k, s])
    colored = gp.Equation(m, "colored", domain=[o, c, s])
    colored[has[o, c], s] = assign[o, s] <= color[c, s]
    few_colors = gp.Equation(m, "few_colors", domain=s)
    few_colors[s] = gp.Sum(c, color[c, s]) <= MAX_COLORS
    ordered = gp.Equation(m, "ordered", domain=s)
    ordered[s].where[gp.Ord(s) > 1] = gp.Sum(k, capacity[k] * size[k, s]) <= gp.Sum(k, capacity[k] * size[k, s.lag(1)])
    loss = gp.Sum([k, s], capacity[k] * size[k, s]) - gp.Sum(o, width[o])
    model = gp.Model(m, "slabs", equations=m.getEquations(), problem="MIP", sense="min", objective=loss)
    model.solve(options=gp.Options(relative_optimality_gap=0, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value)}


if __name__ == "__main__":
    print(solve())
