"""Link four different digits 0..3 with the number that they form (toNum.py)."""

import _a_pool
import gamspy as gp

N, BASE = 4, 10


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(N)], description="positions")
    d = gp.Set(m, "d", records=range(N), description="digits")
    x = gp.Variable(m, "x", type="binary", domain=[i, d], description="digit d is at position i")
    y = gp.Variable(m, "y", type="integer", description="the number")
    y.up[...] = BASE**N - 1

    one_digit = gp.Equation(m, "one_digit", domain=i)
    one_digit[i] = gp.Sum(d, x[i, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(i, x[i, d]) == 1
    to_num = gp.Equation(m, "to_num")
    to_num[...] = y == gp.Sum([i, d], BASE ** (N - gp.Ord(i)) * d.val * x[i, d])
    model = gp.Model(m, "number", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = {}
    for levels, number in _a_pool.enumerate_solutions(model, x, y):
        digit = _a_pool.chosen(levels)
        solutions[" ".join(str(digit[f"i{k}"]) for k in range(N))] = round(number[()])
    return {"n_solutions": len(solutions), "solutions": solutions}


if __name__ == "__main__":
    print(solve())
