"""Cryptarithm CP + IS + FUN = TRUE, all 72 solutions (cp_is_fun_sat.py, constraint_solver/samples/cp_is_fun_cp.py).

A solution is reported as the string of the digits of C, P, I, S, F, U, N, T, R, E.
"""

import _pool
import gamspy as gp

LETTERS = "CPISFUNTRE"
WORDS = {"CP": 1, "IS": 1, "FUN": 1, "TRUE": -1}


def solve():
    weight = dict.fromkeys(LETTERS, 0)
    for word, sign in WORDS.items():
        for power, letter in enumerate(reversed(word)):
            weight[letter] += sign * 10**power

    m = gp.Container()
    c = gp.Set(m, "c", records=list(LETTERS), description="letters")
    d = gp.Set(m, "d", records=range(10), description="digits")
    val = gp.Parameter(m, "val", domain=d, records=[(k, k) for k in range(10)])
    w = gp.Parameter(m, "w", domain=c, records=list(weight.items()), description="net place value of the letter")
    x = gp.Variable(m, "x", type="binary", domain=[c, d], description="letter c is digit d")
    x.fx["C", "0"] = 0
    x.fx["I", "0"] = 0
    x.fx["F", "0"] = 0
    x.fx["T", "0"] = 0

    one_digit = gp.Equation(m, "one_digit", domain=c)
    one_digit[c] = gp.Sum(d, x[c, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(c, x[c, d]) <= 1
    addition = gp.Equation(m, "addition")
    addition[...] = gp.Sum([c, d], w[c] * val[d] * x[c, d]) == 0

    model = gp.Model(m, "cryptarithm", equations=[one_digit, different, addition], problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _pool.enumerate_solutions(model, x):
        digit = dict(levels)
        solutions.append("".join(d for c in LETTERS for (letter, d) in digit if letter == c))
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
