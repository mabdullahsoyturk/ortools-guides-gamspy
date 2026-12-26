"""Two-variable integer program (integer_programming.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x1 = gp.Variable(m, "x1", type="integer")
    x2 = gp.Variable(m, "x2", type="integer")
    cover = gp.Equation(m, "cover")
    cover[...] = 3 * x1 + 2 * x2 >= 17
    model = gp.Model(m, "ip", equations=[cover], problem="MIP", sense="min", objective=x1 + 2 * x2)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x1": float(x1.toValue()), "x2": float(x2.toValue())}


if __name__ == "__main__":
    print(solve())
