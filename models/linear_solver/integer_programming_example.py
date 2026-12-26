"""Small integer program with three constraints (integer_programming_example.py, sat/samples/cp_sat_example.py)."""

import gamspy as gp

COEFFICIENTS = {"c0": (2, 7, 3), "c1": (3, -5, 7), "c2": (5, 2, -6)}
LIMITS = {"c0": 50, "c1": 45, "c2": 37}
VALUES = {"x": 2, "y": 2, "z": 3}


def solve():
    m = gp.Container()
    j = gp.Set(m, "j", records=list(VALUES), description="variables")
    i = gp.Set(m, "i", records=list(LIMITS), description="constraints")
    a = gp.Parameter(
        m,
        "a",
        domain=[i, j],
        records=[(row, col, v) for row, vals in COEFFICIENTS.items() for col, v in zip(VALUES, vals)],
    )
    b = gp.Parameter(m, "b", domain=i, records=list(LIMITS.items()))
    c = gp.Parameter(m, "c", domain=j, records=list(VALUES.items()))
    v = gp.Variable(m, "v", type="integer", domain=j)
    v.up[j] = gp.SpecialValues.POSINF
    limit = gp.Equation(m, "limit", domain=i)
    limit[i] = gp.Sum(j, a[i, j] * v[j]) <= b[i]
    model = gp.Model(m, "ip", equations=[limit], problem="MIP", sense="max", objective=gp.Sum(j, c[j] * v[j]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, **{k: round(level) for k, level in v.toDict().items()}}


if __name__ == "__main__":
    print(solve())
