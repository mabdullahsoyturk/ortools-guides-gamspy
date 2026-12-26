"""Tile a 60 x 50 rectangle with as few squares as possible (cover_rectangle_sat.py).

The number of squares is increased until the model is feasible. The size of a square is chosen with binaries, so that
its area is linear. As upstream, the squares are sorted by size and the smallest one starts in the lower left quarter.
"""

import gamspy as gp

WIDTH, HEIGHT = 60, 50


def tiles(count):
    """Whether `count` squares tile the rectangle, and their sizes."""
    m = gp.Container()
    q = gp.Set(m, "q", records=range(count), description="squares")
    i, j = gp.Alias(m, "i", q), gp.Alias(m, "j", q)
    s = gp.Set(m, "s", records=range(1, HEIGHT + 1), description="sizes")
    has = gp.Variable(m, "has", type="binary", domain=[q, s], description="square q has size s")
    x = gp.Variable(m, "x", type="positive", domain=q)
    y = gp.Variable(m, "y", type="positive", domain=q)
    size = gp.Variable(m, "size", type="positive", domain=q)
    left = gp.Variable(m, "left", type="binary", domain=[q, q], description="i is left of j")
    below = gp.Variable(m, "below", type="binary", domain=[q, q], description="i is below j")
    x.up["0"] = (WIDTH + 1) // 2 - 1
    y.up["0"] = (HEIGHT + 1) // 2 - 1

    def equation(name, domain=None):
        equations.append(gp.Equation(m, name, domain=domain))
        return equations[-1]

    equations = []
    equation("one_size", q)[q] = gp.Sum(s, has[q, s]) == 1
    equation("define_size", q)[q] = size[q] == gp.Sum(s, s.val * has[q, s])
    equation("area")[...] = gp.Sum([q, s], s.val * s.val * has[q, s]) == WIDTH * HEIGHT
    equation("in_width", q)[q] = x[q] + size[q] <= WIDTH
    equation("in_height", q)[q] = y[q] + size[q] <= HEIGHT
    if count > 1:
        equation("sorted_sizes", q)[q].where[gp.Ord(q) > 1] = size[q.lag(1)] <= size[q]
        different = ~i.sameAs(j)
        equation("separate_x", [q, q])[i, j].where[different] = x[i] + size[i] <= x[j] + WIDTH * (1 - left[i, j])
        equation("separate_y", [q, q])[i, j].where[different] = y[i] + size[i] <= y[j] + HEIGHT * (1 - below[i, j])
        ways = left[i, j] + left[j, i] + below[i, j] + below[j, i]
        equation("apart", [q, q])[i, j].where[gp.Ord(i) < gp.Ord(j)] = ways >= 1
    model = gp.Model(m, "tiling", equations=equations, problem="MIP", sense="feasibility")
    model.solve(solver="cplex", options=gp.Options(threads=4))
    if model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer):
        return [round(v) for v in size.toDense()]
    assert model.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible), model.status
    return None


def solve():
    count = 1
    while (sizes := tiles(count)) is None:
        count += 1
    return {"objective": count, "sizes": sizes}


if __name__ == "__main__":
    print(solve())
