"""Fit a nondecreasing polynomial of degree four to measurements (least_square.py).

Despite its name, the script does not minimize squares: the objective is the plain sum of the residuals F - p(t), so
the model is an LP and its optimum is negative. The polynomial must be 0 at t = 20 and 100 at t = 700, and its slope
must not be negative at any measured temperature. The coefficients are bounded by 100. The variables here are
b[j] = 700**j * a[j], which keeps the coefficients of the LP between 0 and 1.
"""

import gamspy as gp

TEMPERATURE = [20, 30, 80, 125, 175, 225, 275, 325, 360, 420, 495, 540, 630, 700]
GAS = [0.0, 5.8, 14.7, 31.6, 43.2, 58.3, 78.4, 89.4, 96.4, 99.1, 99.5, 99.9, 100.0, 100.0]
DEGREE = 4
SCALE = 700


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"p{k}" for k in range(len(GAS))], description="measurements")
    j = gp.Set(m, "j", records=[f"d{k}" for k in range(DEGREE + 1)], description="degrees")
    gas = gp.Parameter(m, "gas", domain=i, records=[(f"p{k}", v) for k, v in enumerate(GAS)])
    power = gp.Parameter(
        m,
        "power",
        domain=[i, j],
        records=[(f"p{k}", f"d{e}", (t / SCALE) ** e) for k, t in enumerate(TEMPERATURE) for e in range(DEGREE + 1)],
    )
    slope = gp.Parameter(
        m,
        "slope",
        domain=[i, j],
        description="SCALE times the derivative of each scaled power",
        records=[
            (f"p{k}", f"d{e}", e * (t / SCALE) ** (e - 1))
            for k, t in enumerate(TEMPERATURE)
            for e in range(1, DEGREE + 1)
        ],
    )
    b = gp.Variable(m, "b", type="free", domain=j, description="scaled coefficients")
    limit = gp.Parameter(m, "limit", domain=j, records=[(f"d{e}", 100.0 * SCALE**e) for e in range(DEGREE + 1)])
    b.lo[j] = -limit[j]
    b.up[j] = limit[j]
    first = gp.Equation(m, "first")
    first[...] = gp.Sum(j, power["p0", j] * b[j]) == 0
    last = gp.Equation(m, "last")
    last[...] = gp.Sum(j, power[f"p{len(GAS) - 1}", j] * b[j]) == 100
    increasing = gp.Equation(m, "increasing", domain=i)
    increasing[i] = gp.Sum(j, slope[i, j] * b[j]) >= 0
    model = gp.Model(
        m,
        "fit",
        equations=[first, last, increasing],
        problem="LP",
        sense="min",
        objective=gp.Sum(i, gas[i] - gp.Sum(j, power[i, j] * b[j])),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    levels = b.toDict()
    return {
        "objective": model.objective_value,
        "coefficients": [levels[f"d{e}"] / SCALE**e for e in range(DEGREE + 1)],
        "scaled_coefficients": [levels[f"d{e}"] for e in range(DEGREE + 1)],
    }


if __name__ == "__main__":
    print(solve())
