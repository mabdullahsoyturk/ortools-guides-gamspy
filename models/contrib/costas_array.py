"""All Costas arrays of order 6 (costas_array.py).

A permutation is a Costas array if, for every distance between columns, the differences of the entries are distinct. The
redundant constraints on the differences of upstream follow from their definition and are left out.
"""

import _b_solutions
import gamspy as gp

N = 6


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(1, N + 1)], description="columns")
    j = gp.Alias(m, "j", i)
    v = gp.Set(m, "v", records=range(1, N + 1), description="values")
    k = gp.Set(m, "k", records=[f"k{k}" for k in range(1, N)], description="distance between two columns")
    d = gp.Set(m, "d", records=[f"d{x}" for x in range(2 * N - 1)], description="differences")
    size = gp.Parameter(m, "size", domain=d, records=[(f"d{x}", x - N + 1) for x in range(2 * N - 1)])
    apart = gp.Set(
        m,
        "apart",
        domain=[k, i, i],
        records=[(f"k{b - a}", f"i{a}", f"i{b}") for a in range(1, N + 1) for b in range(a + 1, N + 1)],
    )
    entry = gp.Variable(m, "entry", type="binary", domain=[i, v], description="column i has value v")
    is_diff = gp.Variable(m, "is_diff", type="binary", domain=[k, j, d], description="column j minus column j-k is d")

    one_value = gp.Equation(m, "one_value", domain=i)
    one_value[i] = gp.Sum(v, entry[i, v]) == 1
    one_column = gp.Equation(m, "one_column", domain=v)
    one_column[v] = gp.Sum(i, entry[i, v]) == 1
    one_diff = gp.Equation(m, "one_diff", domain=[k, i, j])
    one_diff[apart[k, i, j]] = gp.Sum(d, is_diff[k, j, d]) == 1
    link = gp.Equation(m, "link", domain=[k, i, j])
    link[apart[k, i, j]] = gp.Sum(d, size[d] * is_diff[k, j, d]) == gp.Sum(v, v.val * (entry[j, v] - entry[i, v]))
    distinct = gp.Equation(m, "distinct", domain=[k, d])
    distinct[k, d] = gp.Sum(apart[k, i, j], is_diff[k, j, d]) <= 1

    equations = [one_value, one_column, one_diff, link, distinct]
    model = gp.Model(m, "costas", equations=equations, problem="MIP", sense="feasibility")
    solutions = _b_solutions.vectors(model, entry, N)
    return {"n_solutions": len(solutions), "arrays": solutions}


if __name__ == "__main__":
    print(solve())
