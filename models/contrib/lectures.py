"""Fewest hours for six lectures when seven pairs must not clash, a graph colouring problem (lectures.py)."""

import gamspy as gp

CLASHES = [(1, 2), (1, 4), (3, 5), (2, 6), (4, 5), (5, 6), (1, 6)]
LECTURES = 6


def solve():
    m = gp.Container()
    c = gp.Set(m, "c", records=range(LECTURES), description="hours (colours)")
    v = gp.Set(m, "v", records=[f"v{k}" for k in range(1, LECTURES + 1)], description="lectures")
    w = gp.Alias(m, "w", v)
    clash = gp.Set(m, "clash", domain=[v, w], records=[(f"v{a}", f"v{b}") for a, b in CLASHES])
    x = gp.Variable(m, "x", type="binary", domain=[v, c], description="lecture v is given in hour c")
    # symmetry: the first lecture is in hour 0, the second in hour 0 or 1
    x.fx["v1", "0"] = 1
    x.fx["v2", c].where[c.val > 1] = 0
    last = gp.Variable(m, "last", type="positive", description="last hour used")

    given = gp.Equation(m, "given", domain=v)
    given[v] = gp.Sum(c, x[v, c]) == 1
    different = gp.Equation(m, "different", domain=[v, w, c])
    different[clash[v, w], c] = x[v, c] + x[w, c] <= 1
    maximum = gp.Equation(m, "maximum", domain=v)
    maximum[v] = last >= gp.Sum(c, c.val * x[v, c])
    model = gp.Model(m, "lectures", equations=m.getEquations(), problem="MIP", sense="min", objective=last)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "colors": round(model.objective_value) + 1}


if __name__ == "__main__":
    print(solve())
