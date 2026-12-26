"""Small MIP and a modified copy of it (simple_mip_program.py, simple_mip_program_mb.py, clone_model_mb.py).

`clone_model_mb.py` copies the model, adds a binary z to the bound on x and requires x >= 1. The copy is
expressed here as a second model that swaps one equation and shares the other one.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="integer")
    y = gp.Variable(m, "y", type="integer")
    z = gp.Variable(m, "z", type="binary")
    x.up = gp.SpecialValues.POSINF
    y.up = gp.SpecialValues.POSINF
    c1 = gp.Equation(m, "c1")
    c1[...] = x + 7 * y <= 17.5
    c2 = gp.Equation(m, "c2")
    c2[...] = x <= 3.5

    def optimize(name, equations):
        model = gp.Model(m, name, equations=equations, problem="MIP", sense="max", objective=x + 10 * y)
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        return model.objective_value

    objective = optimize("original", [c1, c2])
    solution = {"x": float(x.toValue()), "y": float(y.toValue())}

    c2_copy = gp.Equation(m, "c2_copy", description="c2 with the extra term 2 z")
    c2_copy[...] = x + 2 * z <= 3.5
    at_least_one = gp.Equation(m, "at_least_one")
    at_least_one[...] = x >= 1
    return {"objective": objective, **solution, "clone_objective": optimize("clone", [c1, c2_copy, at_least_one])}


if __name__ == "__main__":
    print(solve())
