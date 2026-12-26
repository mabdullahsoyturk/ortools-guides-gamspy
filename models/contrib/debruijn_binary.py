"""Sequences of the eight 3-bit numbers in which neighbours overlap in two bits (debruijn_binary.py).

The loops of the upstream script end one step too early, so some overlaps are not required and its 288 solutions
contain sequences that are not de Bruijn sequences. solve() counts the solutions of that model and of the complete one.
"""

import _a_pool
import gamspy as gp

BASE, N, M = 2, 3, 8


def sequences(complete):
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(M)], description="positions")
    j = gp.Set(m, "j", records=[f"j{k}" for k in range(N)], description="places of a digit")
    c = gp.Set(m, "c", records=range(BASE**N), description="numbers")
    d = gp.Set(m, "d", records=[f"d{k}" for k in range(BASE)], description="digits")
    digit = gp.Parameter(m, "digit", domain=[c, j], description="digit j of number c")
    digit[c, j] = gp.math.mod(gp.math.floor(c.val / BASE ** (N - gp.Ord(j))), BASE)
    x = gp.Variable(m, "x", type="binary", domain=[i, c], description="number c is at position i")

    one_number = gp.Equation(m, "one_number", domain=i)
    one_number[i] = gp.Sum(c, x[i, c]) == 1
    different = gp.Equation(m, "different", domain=c)
    different[c] = gp.Sum(i, x[i, c]) <= 1
    overlap = gp.Equation(m, "overlap", domain=[i, j], description="digit j at i is digit j-1 at i+1")
    required = ~j.first if complete else ~j.first & ~j.last & (gp.Ord(i) <= M - 2)
    overlap[i, j].where[required & ~i.last] = gp.Sum(c, digit[c, j] * x[i, c]) == gp.Sum(
        c, digit[c, j.lag(1)] * x[i.lead(1), c]
    )
    around = gp.Equation(m, "around", domain=j, description="the last number overlaps with the first one")
    around[j].where[~j.first] = gp.Sum(c, digit[c, j] * x[f"i{M - 1}", c]) == gp.Sum(c, digit[c, j.lag(1)] * x["i0", c])
    same_count = gp.Equation(m, "same_count", domain=d, description="all first digits occur equally often")
    same_count[d] = gp.Sum(gp.Domain(i, c).where[digit[c, "j0"] == gp.Ord(d) - 1], x[i, c]) == M / BASE
    model = gp.Model(m, "debruijn", equations=m.getEquations(), problem="MIP", sense="feasibility")
    found = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        number = _a_pool.chosen(levels)
        found.append(" ".join(str(number[f"i{k}"]) for k in range(M)))
    return sorted(found)


def solve():
    upstream, complete = sequences(False), sequences(True)
    return {"n_solutions": len(upstream), "solutions": upstream, "n_complete": len(complete), "complete": complete}


if __name__ == "__main__":
    print(solve())
