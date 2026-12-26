"""Place 1..8 on a graph such that adjacent nodes have no consecutive numbers (place_number_puzzle.py)."""

import _a_pool
import gamspy as gp

N = 8
NEIGHBOURS = {1: [2, 3, 4], 2: [1, 3, 5, 6], 3: [2, 4, 6, 7], 4: [1, 3, 6, 7], 5: [2, 3, 6, 8], 6: [2, 3, 4, 5, 7, 8],
              7: [3, 4, 6, 8], 8: [5, 6, 7]}  # fmt: skip


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=range(1, N + 1), description="numbers")
    i = gp.Set(m, "i", records=[f"n{k}" for k in range(1, N + 1)], description="nodes")
    j = gp.Alias(m, "j", i)
    adjacent = gp.Set(m, "adjacent", domain=[i, j])
    adjacent.setRecords([(f"n{a}", f"n{b}") for a, nodes in NEIGHBOURS.items() for b in nodes])
    x = gp.Variable(m, "x", type="binary", domain=[i, v], description="node i has number v")

    one_number = gp.Equation(m, "one_number", domain=i)
    one_number[i] = gp.Sum(v, x[i, v]) == 1
    different = gp.Equation(m, "different", domain=v)
    different[v] = gp.Sum(i, x[i, v]) == 1
    not_consecutive = gp.Equation(m, "not_consecutive", domain=[i, j, v])
    linked = adjacent[i, j] | adjacent[j, i]
    not_consecutive[i, j, v].where[linked & ~v.last] = x[i, v] + x[j, v.lead(1)] <= 1
    symmetry = gp.Equation(m, "symmetry")
    symmetry[...] = gp.Sum(v, v.val * x["n1", v]) <= gp.Sum(v, v.val * x[f"n{N}", v]) - 1
    model = gp.Model(m, "place", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        number = _a_pool.chosen(levels)
        solutions.append([number[f"n{k}"] for k in range(1, N + 1)])
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
