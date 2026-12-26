"""Two-variable LP, the first example of the guide (basic_example.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="positive")
    y = gp.Variable(m, "y", type="positive")
    x.up = 1
    y.up = 2
    ct = gp.Equation(m, "ct")
    ct[...] = x + y <= 2
    model = gp.Model(m, "basic", equations=[ct], problem="LP", sense="max", objective=3 * x + y)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": float(x.toValue()), "y": float(y.toValue())}


if __name__ == "__main__":
    print(solve())
