"""Index of the first binary variable that is true (index_first_boolvar_true_sample_sat.py).

Upstream writes the index as a minimum. Here first[i] = 1 marks the first true variable. The index is 5 if none is true.
All 32 solutions are enumerated; the keys are the values of the five variables.
"""

import _pool
import gamspy as gp

N = 5


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(N), description="binary variables")
    k = gp.Alias(m, "k", i)
    val = gp.Parameter(m, "val", domain=i, records=[(n, n) for n in range(N)])
    b = gp.Variable(m, "b", type="binary", domain=i)
    first = gp.Variable(m, "first", type="binary", domain=i, description="i is the first true variable")
    none = gp.Variable(m, "none", type="binary", description="no variable is true")
    index = gp.Variable(m, "first_index", type="positive")

    one_case = gp.Equation(m, "one_case")
    one_case[...] = gp.Sum(i, first[i]) + none == 1
    is_true = gp.Equation(m, "is_true", domain=i)
    is_true[i] = first[i] <= b[i]
    not_later = gp.Equation(
        m, "not_later", domain=i, description="a true variable has its index or an earlier one first"
    )
    not_later[i] = b[i] <= gp.Sum(k.where[val[k] <= val[i]], first[k])
    define_index = gp.Equation(m, "define_index")
    define_index[...] = index == gp.Sum(i, val[i] * first[i]) + N * none

    model = gp.Model(
        m, "first_true", equations=[one_case, is_true, not_later, define_index], problem="MIP", sense="feasibility"
    )
    solutions = _pool.enumerate_solutions(model, b, index)
    return {"index": {"".join("1" if str(n) in level else "0" for n in range(N)): at for level, at in solutions}}


if __name__ == "__main__":
    print(solve())
