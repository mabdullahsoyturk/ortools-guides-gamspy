"""Linear forms of Boolean constraints (boolean_product_sample_sat.py, bool_or_sample_sat.py, reified_sample_sat.py).

All solutions of the three upstream models are enumerated: p = x y, (x or not y), and b implies (x and not y).
"""

import _pool
import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="binary")
    y = gp.Variable(m, "y", type="binary")
    p = gp.Variable(m, "p", type="binary")
    b = gp.Variable(m, "b", type="binary")

    both_imply_p = gp.Equation(m, "both_imply_p", description="not x or not y or p")
    both_imply_p[...] = (1 - x) + (1 - y) + p >= 1
    p_implies_x = gp.Equation(m, "p_implies_x")
    p_implies_x[...] = p <= x
    p_implies_y = gp.Equation(m, "p_implies_y")
    p_implies_y[...] = p <= y
    bool_or = gp.Equation(m, "bool_or", description="x or not y")
    bool_or[...] = x + (1 - y) >= 1
    b_implies_x = gp.Equation(m, "b_implies_x")
    b_implies_x[...] = b <= x
    b_implies_not_y = gp.Equation(m, "b_implies_not_y")
    b_implies_not_y[...] = b <= 1 - y

    def solutions(name, equations, *variables):
        model = gp.Model(m, name, equations=equations, problem="MIP", sense="feasibility")
        return sorted(list(s) for s in _pool.enumerate_solutions(model, *variables))

    return {
        "product_xyp": solutions("product", [both_imply_p, p_implies_x, p_implies_y], x, y, p),
        "bool_or_xy": solutions("disjunction", [bool_or], x, y),
        "reified_xyb": solutions("reified", [b_implies_x, b_implies_not_y], x, y, b),
    }


if __name__ == "__main__":
    print(solve())
