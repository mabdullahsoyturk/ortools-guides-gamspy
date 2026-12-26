"""Langford sequences: between the two copies of the number i are i other numbers, i = 1..8 (langford.py)."""

import _a_pool
import gamspy as gp

K = 8


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=range(2 * K), description="positions")
    q = gp.Alias(m, "q", p)
    i = gp.Set(m, "i", records=[f"n{k}" for k in range(1, K + 1)], description="numbers")
    x = gp.Variable(m, "x", type="binary", domain=[i, p], description="the first copy of i is at position p")
    x.fx[i, p].where[p.val + gp.Ord(i) + 1 > 2 * K - 1] = 0

    one_position = gp.Equation(m, "one_position", domain=i)
    one_position[i] = gp.Sum(p, x[i, p]) == 1
    one_number = gp.Equation(m, "one_number", domain=q)
    second = p.val + gp.Ord(i) + 1 == q.val
    one_number[q] = gp.Sum(i, x[i, q]) + gp.Sum(gp.Domain(i, p).where[second], x[i, p]) == 1
    not_reversed = gp.Equation(m, "not_reversed", description="the first number is less than the last")
    last = p.val + gp.Ord(i) + 1 == 2 * K - 1
    not_reversed[...] = gp.Sum(i, gp.Ord(i) * x[i, "0"]) <= gp.Sum(gp.Domain(i, p).where[last], gp.Ord(i) * x[i, p]) - 1
    model = gp.Model(m, "langford", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        sequence = [0] * (2 * K)
        for name, position in levels:
            number = int(name[1:])
            sequence[int(position)] = sequence[int(position) + number + 1] = number
        assert 0 not in sequence
        solutions.append(" ".join(map(str, sequence)))
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
