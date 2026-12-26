"""Code of nine different digits C1..C9 with sum, product and order conditions (safe_cracking.py).

The product C1 * C2 * C3 is linearized with one binary per triple of digits whose product can be C8 + C9.
"""

import _a_pool
import gamspy as gp

N = 9


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=range(1, N + 1), description="digits")
    a, b, c = (gp.Alias(m, name, v) for name in "abc")
    i = gp.Set(m, "i", records=[f"C{k}" for k in range(1, N + 1)], description="positions")
    x = gp.Variable(m, "x", type="binary", domain=[i, v], description="position i has digit v")
    x.fx[i, v].where[v.val == gp.Ord(i)] = 0  # no digit at its own position
    triple = gp.Set(m, "triple", domain=[a, b, c], description="possible values of C1, C2 and C3")
    triple[a, b, c] = a.val * b.val * c.val <= 2 * N - 1
    t = gp.Variable(m, "t", type="binary", domain=[a, b, c])

    def digit(position):
        return gp.Sum(v, v.val * x[position, v])

    one_digit = gp.Equation(m, "one_digit", domain=i)
    one_digit[i] = gp.Sum(v, x[i, v]) == 1
    different = gp.Equation(m, "different", domain=v)
    different[v] = gp.Sum(i, x[i, v]) == 1
    first = gp.Equation(m, "first", domain=a)
    first[a] = gp.Sum(triple[a, b, c], t[a, b, c]) == x["C1", a]
    second = gp.Equation(m, "second", domain=b)
    second[b] = gp.Sum(triple[a, b, c], t[a, b, c]) == x["C2", b]
    third = gp.Equation(m, "third", domain=c)
    third[c] = gp.Sum(triple[a, b, c], t[a, b, c]) == x["C3", c]
    difference = gp.Equation(m, "difference")
    difference[...] = digit("C4") - digit("C6") == digit("C7")
    product = gp.Equation(m, "product")
    product[...] = gp.Sum(triple[a, b, c], a.val * b.val * c.val * t[a, b, c]) == digit("C8") + digit("C9")
    less = gp.Equation(m, "less")
    less[...] = digit("C2") + digit("C3") + digit("C6") <= digit("C8") - 1
    order = gp.Equation(m, "order")
    order[...] = digit("C9") <= digit("C8") - 1
    model = gp.Model(m, "safe", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        value = _a_pool.chosen(levels)
        solutions.append([value[f"C{k}"] for k in range(1, N + 1)])
    return {"n_solutions": len(solutions), "solutions": solutions}


if __name__ == "__main__":
    print(solve())
