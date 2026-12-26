"""Split 1..16 into two sets with equal size, sum and sum of squares, all solutions (set_partition.py).

The script forbids common elements with products of binaries and requires 16 memberships in total; here every number is
in exactly one set, which is the same condition. The number 1 is in the first set, as in the script.
"""

import gamspy as gp
from _d_pool import enumerate_solutions

N = 16
N_SETS = 2


def solve():
    m = gp.Container()
    k = gp.Set(m, "k", records=range(1, N + 1), description="numbers")
    s = gp.Set(m, "s", records=[f"set{i}" for i in range(N_SETS)], description="sets")
    x = gp.Variable(m, "x", type="binary", domain=[s, k], description="number k is in set s")
    x.fx["set0", "1"] = 1
    once = gp.Equation(m, "once", domain=k)
    once[k] = gp.Sum(s, x[s, k]) == 1
    equations = [once]
    for name, weight in (("size", 1), ("total", k.val), ("squares", gp.math.sqr(k.val))):
        equal = gp.Equation(m, f"same_{name}", domain=s, description="consecutive sets agree")
        equal[s].where[~s.last] = gp.Sum(k, weight * x[s, k]) == gp.Sum(k, weight * x[s.lead(1), k])
        equations.append(equal)
    model = gp.Model(m, "partition", equations=equations, problem="MIP", sense="feasibility")
    first_sets = sorted(
        sorted(int(number) for name, number in chosen if name == "set0") for (chosen,) in enumerate_solutions(model, x)
    )
    return {
        "n_solutions": len(first_sets),
        "first_sets": first_sets,
        "sums": sorted({sum(numbers) for numbers in first_sets}),
        "sums_squared": sorted({sum(v * v for v in numbers) for numbers in first_sets}),
    }


if __name__ == "__main__":
    print(solve())
