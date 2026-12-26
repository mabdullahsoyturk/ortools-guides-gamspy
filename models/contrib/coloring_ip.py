"""Color the graph myciel3 with as few colors as possible (coloring_ip.py)."""

import gamspy as gp

N_COLORS = 5
N_NODES = 11
EDGES = [(1, 2), (1, 4), (1, 7), (1, 9), (2, 3), (2, 6), (2, 8), (3, 5), (3, 7), (3, 10)]
EDGES += [(4, 5), (4, 6), (4, 10), (5, 8), (5, 9), (6, 11), (7, 11), (8, 11), (9, 11), (10, 11)]


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=range(1, N_NODES + 1), description="nodes")
    w = gp.Alias(m, "w", v)
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(N_COLORS)], description="colors")
    edge = gp.Set(m, "edge", domain=[v, v], records=EDGES)
    x = gp.Variable(m, "x", type="binary", domain=[v, c], description="node v has color c")
    u = gp.Variable(m, "u", type="binary", domain=c, description="color c is used")
    one_color = gp.Equation(m, "one_color", domain=v)
    one_color[v] = gp.Sum(c, x[v, c]) == 1
    different = gp.Equation(m, "different", domain=[v, v, c], description="the ends of an edge differ in color")
    different[edge[v, w], c] = x[v, c] + x[w, c] <= u[c]
    model = gp.Model(
        m, "coloring", equations=[one_color, different], problem="MIP", sense="min", objective=gp.Sum(c, u[c])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    color = {int(node): name for (node, name), level in x.toDict().items() if level > 0.5}
    assert len(color) == N_NODES and all(color[a] != color[b] for a, b in EDGES)
    return {"objective": model.objective_value, "color": color}


if __name__ == "__main__":
    print(solve())
