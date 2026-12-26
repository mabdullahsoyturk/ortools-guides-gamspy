"""Magic squares: one of order 4 and all eight of order 3 (magic_square.py, magic_square_mip.py).

Upstream prints the first 101 squares of order 4. All of them have the sum 34, so here one square is computed and its
rules are checked. The squares of order 3, the default of magic_square_mip.py, are enumerated.
"""

import _a_pool
import gamspy as gp


def build(n):
    m = gp.Container()
    v = gp.Set(m, "v", records=range(1, n * n + 1), description="numbers")
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(n)], description="rows and columns")
    j = gp.Alias(m, "j", i)
    x = gp.Variable(m, "x", type="binary", domain=[i, j, v], description="number v is on field (i, j)")
    s = gp.Variable(m, "s", description="sum of every line")

    one_number = gp.Equation(m, "one_number", domain=[i, j])
    one_number[i, j] = gp.Sum(v, x[i, j, v]) == 1
    different = gp.Equation(m, "different", domain=v)
    different[v] = gp.Sum([i, j], x[i, j, v]) == 1
    rows = gp.Equation(m, "rows", domain=i)
    rows[i] = gp.Sum([j, v], v.val * x[i, j, v]) == s
    columns = gp.Equation(m, "columns", domain=j)
    columns[j] = gp.Sum([i, v], v.val * x[i, j, v]) == s
    diagonal = gp.Equation(m, "diagonal")
    diagonal[...] = gp.Sum([i, v], v.val * x[i, i, v]) == s
    other_diagonal = gp.Equation(m, "other_diagonal")
    other_diagonal[...] = gp.Sum(gp.Domain(i, j, v).where[gp.Ord(i) + gp.Ord(j) == n + 1], v.val * x[i, j, v]) == s
    return gp.Model(m, "magic", equations=m.getEquations(), problem="MIP", sense="feasibility"), x, s


def table(levels, n):
    number = {(a, b): int(c) for a, b, c in levels}
    square = [[number[f"i{a}", f"i{b}"] for b in range(n)] for a in range(n)]
    lines = [*square, *map(list, zip(*square)), [square[a][a] for a in range(n)], [square[a][~a] for a in range(n)]]
    assert sorted(sum(square, [])) == list(range(1, n * n + 1))
    assert len({sum(line) for line in lines}) == 1
    return square


def solve():
    model, x, s = build(4)
    model.solve(solver="cplex", options=gp.Options(threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    records = x.records[x.records["level"] > 0.5]
    square = table(records.iloc[:, :3].itertuples(index=False, name=None), 4)
    model3, x3, s3 = build(3)
    squares = [table(levels, 3) for (levels,) in _a_pool.enumerate_solutions(model3, x3)]
    return {
        "sum_4": round(s.toValue()),
        "square_4": square,
        "n_solutions_3": len(squares),
        "squares_3": sorted(squares),
    }


if __name__ == "__main__":
    print(solve())
