"""Extend {1, 3, 8, 120} by a fifth integer such that every product plus one is a square (curious_set_of_integers.py).

Instead of p * p - 1 = x_i * x_j the model has one binary per value 0..10000 and excludes the pairs whose product plus
one is not a square. Four of the five integers are 1, 3, 8 and 120, so every pair contains one of these.
"""

import _a_pool
import gamspy as gp

SIZE, MAX_VALUE = 5, 10000
KNOWN = [1, 3, 8, 120]


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=range(MAX_VALUE + 1), description="values")
    k = gp.Set(m, "k", domain=v, records=KNOWN, description="known members")
    square = gp.Set(m, "square", domain=[k, v], description="k * v + 1 is the square of an integer")
    square[k, v] = gp.math.sqr(gp.math.Round(gp.math.sqrt(k.val * v.val + 1))) == k.val * v.val + 1
    x = gp.Variable(m, "x", type="binary", domain=v, description="value v belongs to the set")

    size = gp.Equation(m, "size")
    size[...] = gp.Sum(v, x[v]) == SIZE
    four_known = gp.Equation(m, "four_known")
    four_known[...] = gp.Sum(k, x[k]) == 4
    compatible = gp.Equation(m, "compatible", domain=[k, v])
    compatible[k, v].where[~square[k, v] & (k.val != v.val)] = x[k] + x[v] <= 1
    model = gp.Model(m, "curious", equations=[size, four_known, compatible], problem="MIP", sense="feasibility")
    solutions = [sorted(int(v) for (v,) in levels) for (levels,) in _a_pool.enumerate_solutions(model, x)]
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
