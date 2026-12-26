"""Sequence in which the number i occurs exactly s_i times (magic_sequence_distribute.py)."""

import gamspy as gp

SIZE = 100


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(SIZE), description="positions, and the numbers that are counted")
    v = gp.Alias(m, "v", i)
    x = gp.Variable(m, "x", type="binary", domain=[i, i], description="the number at position i is v")

    one = gp.Equation(m, "one", domain=i)
    one[i] = gp.Sum(v, x[i, v]) == 1
    count = gp.Equation(m, "count", domain=v)
    count[v] = gp.Sum(i, x[i, v]) == gp.Sum(i, i.val * x[v, i])
    total = gp.Equation(m, "total", description="the numbers of occurrences add up to the length")
    total[...] = gp.Sum([i, v], v.val * x[i, v]) == SIZE
    model = gp.Model(m, "magic", equations=[one, count, total], problem="MIP", sense="feasibility")
    model.solve(solver="cplex", options=gp.Options(threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"sequence": [int(row.argmax()) for row in x.toDense()]}


if __name__ == "__main__":
    print(solve())
