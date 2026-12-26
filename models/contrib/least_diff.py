"""Smallest positive difference ABCDE - FGHIJ with ten different digits (least_diff.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    a = gp.Set(m, "a", records=list("abcdefghij"), description="letters")
    d = gp.Set(m, "d", records=range(10), description="digits")
    weight = {c: 10 ** (4 - k) for k, c in enumerate("abcde")} | {c: -(10 ** (4 - k)) for k, c in enumerate("fghij")}
    w = gp.Parameter(m, "w", domain=a, records=list(weight.items()), description="place value in the difference")
    x = gp.Variable(m, "x", type="binary", domain=[a, d], description="letter a stands for digit d")

    one_digit = gp.Equation(m, "one_digit", domain=a)
    one_digit[a] = gp.Sum(d, x[a, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(a, x[a, d]) == 1
    difference = gp.Sum([a, d], w[a] * d.val * x[a, d])
    above_zero = gp.Equation(m, "above_zero")
    above_zero[...] = difference >= 1
    model = gp.Model(m, "least_diff", equations=m.getEquations(), problem="MIP", sense="min", objective=difference)
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, threads=4), solver_options={"epint": 0})
    assert model.status == gp.ModelStatus.OptimalGlobal
    digits = "".join(str(int(row.argmax())) for row in x.toDense())
    return {"objective": model.objective_value, "x": int(digits[:5]), "y": int(digits[5:])}


if __name__ == "__main__":
    print(solve())
