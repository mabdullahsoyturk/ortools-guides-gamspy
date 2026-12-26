"""Pairs of dice whose sums are distributed like those of two ordinary dice (sicherman_dice.py).

As upstream, the faces may also show 0, which gives four solutions instead of two.
"""

import _a_pool
import gamspy as gp

FACES, MAX_NUMBER = 6, 10
DISTRIBUTION = [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1]


def solve():
    m = gp.Container()
    s = gp.Set(m, "s", records=range(2, 13), description="sums")
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(FACES)], description="faces")
    j = gp.Alias(m, "j", i)
    count = gp.Parameter(m, "count", domain=s, records=list(zip(range(2, 13), DISTRIBUTION)))
    x1 = gp.Variable(m, "x1", type="integer", domain=i, description="first die")
    x2 = gp.Variable(m, "x2", type="integer", domain=i, description="second die")
    x1.up[i] = MAX_NUMBER
    x2.up[i] = MAX_NUMBER
    has_sum = gp.Variable(m, "has_sum", type="binary", domain=[i, j, s], description="faces i and j have sum s")

    # The distribution covers all 36 pairs of faces, so every pair has one of the sums 2..12.
    one_sum = gp.Equation(m, "one_sum", domain=[i, j])
    one_sum[i, j] = gp.Sum(s, has_sum[i, j, s]) == 1
    define_sum = gp.Equation(m, "define_sum", domain=[i, j])
    define_sum[i, j] = gp.Sum(s, s.val * has_sum[i, j, s]) == x1[i] + x2[j]
    distribution = gp.Equation(m, "distribution", domain=s)
    distribution[s] = gp.Sum([i, j], has_sum[i, j, s]) == count[s]
    sorted1 = gp.Equation(m, "sorted1", domain=i)
    sorted1[i].where[~i.last] = x1[i] <= x1[i.lead(1)]
    sorted2 = gp.Equation(m, "sorted2", domain=i)
    sorted2[i].where[~i.last] = x2[i] <= x2[i.lead(1)]
    first_is_smaller = gp.Equation(m, "first_is_smaller", domain=i)
    first_is_smaller[i].where[~i.last] = x1[i] <= x2[i]
    model = gp.Model(m, "sicherman", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = []
    for dice in _a_pool.enumerate_solutions(model, x1, x2, threads=4):
        solutions.append([[round(die.get((f"i{k}",), 0)) for k in range(FACES)] for die in dice])
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
