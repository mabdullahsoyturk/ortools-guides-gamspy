"""Rectangle of maximum area for a given perimeter (non_linear_sat.py).

The product of the two integer sides is kept, so this is a nonconvex MIQCP, solved to global optimality with SCIP.
"""

import gamspy as gp

PERIMETER = 20


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="integer")
    y = gp.Variable(m, "y", type="integer")
    x.up = PERIMETER
    y.up = PERIMETER
    area = gp.Variable(m, "area", type="positive")
    area.up = PERIMETER**2
    perimeter = gp.Equation(m, "perimeter")
    perimeter[...] = 2 * (x + y) == PERIMETER
    product = gp.Equation(m, "product")
    product[...] = area == x * y
    model = gp.Model(m, "rectangle", equations=[perimeter, product], problem="MIQCP", sense="max", objective=area)
    model.solve(solver="scip", options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": float(x.toValue()), "y": float(y.toValue())}


if __name__ == "__main__":
    print(solve())
