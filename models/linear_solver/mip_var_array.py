"""Integer program written over index sets (mip_var_array.py).

The upstream rows are ranges with lower bound 0. The lower bounds are kept.
"""

import gamspy as gp

COEFFICIENTS = [[5, 7, 9, 2, 1], [18, 4, -9, 10, 12], [4, 7, 3, 8, 5], [5, 13, 16, 3, -7]]
BOUNDS = [250, 285, 211, 315]
OBJECTIVE = [7, 8, 2, 9, 6]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(BOUNDS)), description="constraints")
    j = gp.Set(m, "j", records=range(len(OBJECTIVE)), description="variables")
    a = gp.Parameter(
        m, "a", domain=[i, j], records=[(r, c, v) for r, row in enumerate(COEFFICIENTS) for c, v in enumerate(row)]
    )
    b = gp.Parameter(m, "b", domain=i, records=list(enumerate(BOUNDS)))
    c = gp.Parameter(m, "c", domain=j, records=list(enumerate(OBJECTIVE)))
    x = gp.Variable(m, "x", type="integer", domain=j)
    x.up[j] = gp.SpecialValues.POSINF
    upper = gp.Equation(m, "upper", domain=i)
    upper[i] = gp.Sum(j, a[i, j] * x[j]) <= b[i]
    lower = gp.Equation(m, "lower", domain=i)
    lower[i] = gp.Sum(j, a[i, j] * x[j]) >= 0
    model = gp.Model(m, "ip", equations=[upper, lower], problem="MIP", sense="max", objective=gp.Sum(j, c[j] * x[j]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": [round(v) for v in x.toDense()]}


if __name__ == "__main__":
    print(solve())
