"""Pack rectangles that can be rotated into a 30 x 20 bin for maximum value (knapsack_2d_sat.py).

Upstream has three formulations with no-overlap constraints on two axes. Here a binary places an item type with its
lower left corner at an integer position, and every unit square is covered at most once.
"""

import gamspy as gp

ITEMS = {  # width, height, copies, value
    "k1": (20, 4, 2, 338.984),
    "k2": (12, 17, 6, 849.246),
    "k3": (20, 12, 2, 524.022),
    "k4": (16, 7, 9, 263.303),
    "k5": (3, 6, 3, 113.436),
    "k6": (13, 5, 3, 551.072),
    "k7": (4, 7, 6, 86.166),
    "k8": (6, 18, 8, 755.094),
    "k9": (14, 2, 7, 223.516),
    "k10": (9, 11, 5, 369.560),
}
WIDTH, HEIGHT = 30, 20


def solve():
    shapes = {(k, "flat"): (w, h) for k, (w, h, _, _) in ITEMS.items()}
    shapes |= {(k, "turned"): (h, w) for k, (w, h, _, _) in ITEMS.items()}
    m = gp.Container()
    k = gp.Set(m, "k", records=list(ITEMS), description="item types")
    o = gp.Set(m, "o", records=["flat", "turned"], description="orientations")
    x = gp.Set(m, "x", records=range(WIDTH), description="columns")
    y = gp.Set(m, "y", records=range(HEIGHT), description="rows")
    px, py = gp.Alias(m, "px", x), gp.Alias(m, "py", y)
    width = gp.Parameter(m, "width", domain=[k, o], records=[(*s, w) for s, (w, _) in shapes.items()])
    height = gp.Parameter(m, "height", domain=[k, o], records=[(*s, h) for s, (_, h) in shapes.items()])
    copies = gp.Parameter(m, "copies", domain=k, records=[(n, v[2]) for n, v in ITEMS.items()])
    value = gp.Parameter(m, "value", domain=k, records=[(n, v[3]) for n, v in ITEMS.items()])
    place = gp.Variable(m, "place", type="binary", domain=[k, o, x, y])
    fits = gp.Set(m, "fits", domain=[k, o, x, y])
    fits[k, o, x, y] = (x.val + width[k, o] <= WIDTH) & (y.val + height[k, o] <= HEIGHT)

    available = gp.Equation(m, "available", domain=k)
    available[k] = gp.Sum(fits[k, o, x, y], place[k, o, x, y]) <= copies[k]
    covers = (px.val <= x.val) & (px.val > x.val - width[k, o]) & (py.val <= y.val) & (py.val > y.val - height[k, o])
    square = gp.Equation(m, "square", domain=[x, y])
    square[x, y] = gp.Sum(fits[k, o, px, py].where[covers], place[k, o, px, py]) <= 1
    model = gp.Model(
        m,
        "packing",
        equations=[available, square],
        problem="MIP",
        sense="max",
        objective=gp.Sum(fits[k, o, x, y], value[k] * place[k, o, x, y]),
    )
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, threads=4))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
