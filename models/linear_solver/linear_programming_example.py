"""Small LP with two variables and three constraints (linear_programming_example.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="positive")
    y = gp.Variable(m, "y", type="positive")
    c0 = gp.Equation(m, "c0")
    c0[...] = x + 2 * y <= 14
    c1 = gp.Equation(m, "c1")
    c1[...] = 3 * x - y >= 0
    c2 = gp.Equation(m, "c2")
    c2[...] = x - y <= 2
    model = gp.Model(m, "lp", equations=[c0, c1, c2], problem="LP", sense="max", objective=3 * x + 4 * y)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": float(x.toValue()), "y": float(y.toValue())}


if __name__ == "__main__":
    print(solve())
