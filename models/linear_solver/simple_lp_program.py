"""Small LP with dual values (simple_lp_program.py, simple_lp_program_mb.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="positive")
    y = gp.Variable(m, "y", type="positive")
    ct = gp.Equation(m, "ct")
    ct[...] = x + 7 * y <= 17.5
    cap = gp.Equation(m, "cap")
    cap[...] = x <= 3.5
    model = gp.Model(m, "lp", equations=[ct, cap], problem="LP", sense="max", objective=x + 10 * y)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": model.objective_value,
        "x": float(x.toValue()),
        "y": float(y.toValue()),
        "dual_ct": ct.toDense("marginal").item(),
        "reduced_cost_x": x.toDense("marginal").item(),
    }


if __name__ == "__main__":
    print(solve())
