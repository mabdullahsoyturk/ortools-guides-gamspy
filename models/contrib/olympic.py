"""Arrange 1..10 in a triangle in which numbers are the differences of the two numbers below them (olympic.py)."""

import _a_pool
import gamspy as gp

N = 10
# (a, b, c): the difference between a and b is c.
DIFFERENCES = [
    ("X2", "X3", "X1"), ("X4", "X5", "X2"), ("X5", "X6", "X3"), ("X7", "X8", "X4"), ("X8", "X9", "X5"),
    ("X9", "X10", "X6"),
]  # fmt: skip


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=range(1, N + 1), description="numbers")
    i = gp.Set(m, "i", records=[f"X{k}" for k in range(1, N + 1)], description="places")
    a = gp.Alias(m, "a", i)
    b = gp.Alias(m, "b", i)
    minus = gp.Set(m, "minus", domain=[a, b, i], records=DIFFERENCES)
    x = gp.Variable(m, "x", type="binary", domain=[i, v], description="number v is at place i")
    x.fx["X1", "3"] = 1
    level = gp.Variable(m, "level", domain=i, description="number at place i")
    first = gp.Variable(m, "first", type="binary", domain=i, description="the first of the two numbers is larger")

    one_number = gp.Equation(m, "one_number", domain=i)
    one_number[i] = gp.Sum(v, x[i, v]) == 1
    different = gp.Equation(m, "different", domain=v)
    different[v] = gp.Sum(i, x[i, v]) == 1
    define_level = gp.Equation(m, "define_level", domain=i)
    define_level[i] = level[i] == gp.Sum(v, v.val * x[i, v])
    # level[i] is at least the difference in both directions and at most the one in the chosen direction.
    big_m = 2 * N
    bounds = {}
    for name, sign, chosen in (("ab", 1, first[i]), ("ba", -1, 1 - first[i])):
        difference = sign * (level[a] - level[b])
        bounds[name, "lo"] = gp.Equation(m, f"at_least_{name}", domain=[a, b, i])
        bounds[name, "lo"][minus[a, b, i]] = level[i] >= difference
        bounds[name, "up"] = gp.Equation(m, f"at_most_{name}", domain=[a, b, i])
        bounds[name, "up"][minus[a, b, i]] = level[i] <= difference + big_m * (1 - chosen)
    model = gp.Model(m, "olympic", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        number = _a_pool.chosen(levels)
        solutions.append([number[f"X{k}"] for k in range(1, N + 1)])
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
