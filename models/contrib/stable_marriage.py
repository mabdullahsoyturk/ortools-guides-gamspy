"""All stable matchings of four stable marriage problems (stable_marriage.py, stable_marriage_sat.py).

Upstream links wives, husbands and their ranks with element constraints. Here x[m, w] = 1 if man m marries woman w, and
a couple blocks the matching unless one of them has a partner at least as good: the sum over the partners that m likes
at least as much as w, plus those that w prefers to m, is at least 1. The CP-SAT script solves the last problem with
the names of the rank tables exchanged.
"""

import _c_pool
import gamspy as gp

PROBLEMS = {  # ranks that the women give the men, ranks that the men give the women
    "Van Hentenryck": (
        [[1, 2, 4, 3, 5], [3, 5, 1, 2, 4], [5, 4, 2, 1, 3], [1, 3, 5, 4, 2], [4, 2, 3, 5, 1]],
        [[5, 1, 2, 4, 3], [4, 1, 3, 2, 5], [5, 3, 2, 4, 1], [1, 5, 4, 3, 2], [4, 3, 2, 1, 5]],
    ),
    "MathWorld": (
        [
            [3, 1, 5, 2, 8, 7, 6, 9, 4],
            [9, 4, 8, 1, 7, 6, 3, 2, 5],
            [3, 1, 8, 9, 5, 4, 2, 6, 7],
            [8, 7, 5, 3, 2, 6, 4, 9, 1],
            [6, 9, 2, 5, 1, 4, 7, 3, 8],
            [2, 4, 5, 1, 6, 8, 3, 9, 7],
            [9, 3, 8, 2, 7, 5, 4, 6, 1],
            [6, 3, 2, 1, 8, 4, 5, 9, 7],
            [8, 2, 6, 4, 9, 1, 3, 7, 5],
        ],
        [
            [7, 3, 8, 9, 6, 4, 2, 1, 5],
            [5, 4, 8, 3, 1, 2, 6, 7, 9],
            [4, 8, 3, 9, 7, 5, 6, 1, 2],
            [9, 7, 4, 2, 5, 8, 3, 1, 6],
            [2, 6, 4, 9, 8, 7, 5, 1, 3],
            [2, 7, 8, 6, 5, 3, 4, 1, 9],
            [1, 6, 2, 3, 8, 5, 4, 9, 7],
            [5, 6, 9, 1, 2, 8, 4, 3, 7],
            [6, 1, 4, 7, 5, 8, 3, 9, 2],
        ],
    ),
    "Problem 3": (
        [[1, 2, 3, 4], [4, 3, 2, 1], [1, 2, 3, 4], [3, 4, 1, 2]],
        [[1, 2, 3, 4], [2, 1, 3, 4], [1, 4, 3, 2], [4, 3, 1, 2]],
    ),
    "Problem4": (
        [
            *([1, 5, 4, 6, 2, 3], [4, 1, 5, 2, 6, 3], [6, 4, 2, 1, 5, 3]),
            *([1, 5, 2, 4, 3, 6], [4, 2, 1, 5, 6, 3], [2, 6, 3, 5, 1, 4]),
        ],
        [
            *([1, 4, 2, 5, 6, 3], [3, 4, 6, 1, 5, 2], [1, 6, 4, 2, 3, 5]),
            *([6, 5, 3, 4, 2, 1], [3, 1, 2, 4, 5, 6], [2, 3, 1, 6, 5, 4]),
        ],
    ),
}


def stable_matchings(rank_women, rank_men):
    """All stable matchings, each as the list of the wives of the men."""
    n = len(rank_men)
    c = gp.Container()
    m = gp.Set(c, "m", records=[f"man{k}" for k in range(n)], description="men")
    w = gp.Set(c, "w", records=[f"woman{k}" for k in range(n)], description="women")
    m2, w2 = gp.Alias(c, "m2", m), gp.Alias(c, "w2", w)
    by_man = [(f"man{a}", f"woman{b}", v) for a, row in enumerate(rank_men) for b, v in enumerate(row)]
    by_woman = [(f"man{b}", f"woman{a}", v) for a, row in enumerate(rank_women) for b, v in enumerate(row)]
    man_ranks = gp.Parameter(c, "man_ranks", domain=[m, w], records=by_man)
    woman_ranks = gp.Parameter(c, "woman_ranks", domain=[m, w], records=by_woman)
    x = gp.Variable(c, "x", type="binary", domain=[m, w], description="m marries w")
    one_wife = gp.Equation(c, "one_wife", domain=m)
    one_wife[m] = gp.Sum(w, x[m, w]) == 1
    one_husband = gp.Equation(c, "one_husband", domain=w)
    one_husband[w] = gp.Sum(m, x[m, w]) == 1
    stable = gp.Equation(c, "stable", domain=[m, w])
    stable[m, w] = (
        gp.Sum(w2.where[man_ranks[m, w2] <= man_ranks[m, w]], x[m, w2])
        + gp.Sum(m2.where[woman_ranks[m2, w] < woman_ranks[m, w]], x[m2, w])
        >= 1
    )
    model = gp.Model(c, "marriage", equations=c.getEquations(), problem="MIP", sense="feasibility")
    found = [dict(list(pairs)) for (pairs,) in _c_pool.enumerate_solutions(model, x)]
    return sorted([int(wife[f"man{k}"].removeprefix("woman")) for k in range(n)] for wife in found)


def solve():
    return {name: stable_matchings(*ranks) for name, ranks in PROBLEMS.items()}


if __name__ == "__main__":
    print(solve())
