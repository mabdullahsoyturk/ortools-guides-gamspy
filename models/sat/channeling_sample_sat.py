"""Link two integer variables through an intermediate binary (channeling_sample_sat.py).

b = 1 exactly when x >= 5; b implies y = 10 - x and not b implies y = 0. All solutions are returned as [x, y, b].
"""

import _pool
import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="integer")
    y = gp.Variable(m, "y", type="integer")
    x.up = 10
    y.up = 10
    b = gp.Variable(m, "b", type="binary")

    b_then_large = gp.Equation(m, "b_then_large")
    b_then_large[...] = x >= 5 * b
    not_b_then_small = gp.Equation(m, "not_b_then_small")
    not_b_then_small[...] = x <= 4 + 6 * b
    b_then_upper = gp.Equation(m, "b_then_upper")
    b_then_upper[...] = y <= 10 - x + 10 * (1 - b)
    b_then_lower = gp.Equation(m, "b_then_lower")
    b_then_lower[...] = y >= 10 - x - 10 * (1 - b)
    not_b_then_zero = gp.Equation(m, "not_b_then_zero")
    not_b_then_zero[...] = y <= 10 * b

    model = gp.Model(
        m,
        "channeling",
        equations=[b_then_large, not_b_then_small, b_then_upper, b_then_lower, not_b_then_zero],
        problem="MIP",
        sense="feasibility",
    )
    return {"solutions": sorted(list(s) for s in _pool.enumerate_solutions(model, x, y, b))}


if __name__ == "__main__":
    print(solve())
