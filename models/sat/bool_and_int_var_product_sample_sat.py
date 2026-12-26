"""Product p = b x of a binary and an integer variable (bool_and_int_var_product_sample_sat.py).

All solutions are enumerated and returned as [b, x, p].
"""

import _pool
import gamspy as gp

VALUES = [1, 2, 3, 5, 6, 7, 9, 10]


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=VALUES, description="values allowed for x")
    val = gp.Parameter(m, "val", domain=v, records=[(k, k) for k in VALUES])
    b = gp.Variable(m, "b", type="binary")
    is_value = gp.Variable(m, "is_value", type="binary", domain=v)
    x = gp.Variable(m, "x", type="positive")
    p = gp.Variable(m, "p", type="positive")

    one_value = gp.Equation(m, "one_value")
    one_value[...] = gp.Sum(v, is_value[v]) == 1
    define_x = gp.Equation(m, "define_x")
    define_x[...] = x == gp.Sum(v, val[v] * is_value[v])
    zero_if_not_b = gp.Equation(m, "zero_if_not_b")
    zero_if_not_b[...] = p <= 10 * b
    at_most_x = gp.Equation(m, "at_most_x")
    at_most_x[...] = p <= x
    x_if_b = gp.Equation(m, "x_if_b")
    x_if_b[...] = p >= x - 10 * (1 - b)

    model = gp.Model(
        m,
        "product",
        equations=[one_value, define_x, zero_if_not_b, at_most_x, x_if_b],
        problem="MIP",
        sense="feasibility",
    )
    return {"solutions": sorted(list(s) for s in _pool.enumerate_solutions(model, b, x, p))}


if __name__ == "__main__":
    print(solve())
