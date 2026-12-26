"""Integer solutions of Pell's equation x^2 - c y^2 = 1 (pell_equation_sat.py).

Upstream searches up to 5000000 with c = 1, which has no solution. The squares are then too large for the feasibility
tolerance of a floating-point solver, so the range here is 1 to 100, for c = 1 and for c = 7 (one solution). The
products are kept: this is a nonconvex MIQCP.
"""

import gamspy as gp

MAX_VALUE = 100


def pell(c):
    m = gp.Container()
    x = gp.Variable(m, "x", type="integer")
    y = gp.Variable(m, "y", type="integer")
    for v in (x, y):
        v.lo = 1
        v.up = MAX_VALUE
    pell_equation = gp.Equation(m, "pell_equation")
    pell_equation[...] = x * x - c * y * y == 1
    model = gp.Model(m, "pell", equations=[pell_equation], problem="MIQCP", sense="min", objective=1 * x)
    model.solve(solver="scip")
    if model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer):
        return [round(x.toValue()), round(y.toValue())]
    assert model.status in (
        gp.ModelStatus.InfeasibleGlobal,
        gp.ModelStatus.IntegerInfeasible,
        gp.ModelStatus.InfeasibleNoSolution,
    ), model.status
    return "INFEASIBLE"


def solve():
    return {"c_1": pell(1), "c_7": pell(7)}


if __name__ == "__main__":
    print(solve())
