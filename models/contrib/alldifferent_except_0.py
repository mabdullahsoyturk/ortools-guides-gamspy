"""Seven numbers in 0..6 that are all different except for exactly two zeros (alldifferent_except_0.py)."""

import _a_pool
import gamspy as gp

N, ZEROS = 7, 2


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{n}" for n in range(N)], description="numbers")
    v = gp.Set(m, "v", records=range(N), description="values")
    x = gp.Variable(m, "x", type="binary", domain=[i, v], description="number i has value v")

    one_value = gp.Equation(m, "one_value", domain=i)
    one_value[i] = gp.Sum(v, x[i, v]) == 1
    different = gp.Equation(m, "different", domain=v)
    different[v].where[v.val > 0] = gp.Sum(i, x[i, v]) <= 1
    zeros = gp.Equation(m, "zeros")
    zeros[...] = gp.Sum(i, x[i, "0"]) == ZEROS
    model = gp.Model(m, "except_0", equations=[one_value, different, zeros], problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x, threads=4):
        value = _a_pool.chosen(levels)
        solutions.append([value[f"i{n}"] for n in range(N)])
    for solution in solutions:
        nonzero = [a for a in solution if a]
        assert len(nonzero) == N - ZEROS == len(set(nonzero)), solution
    return {"n_solutions": len(solutions)}


if __name__ == "__main__":
    print(solve())
