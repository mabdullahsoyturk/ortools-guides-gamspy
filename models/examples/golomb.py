"""Golomb ruler: seven marks with pairwise different distances and minimal length (golomb_sat.py, golomb8.py).

The default order upstream is 8 (length 34), which takes several minutes as a MIP; order 7 is used here (`--order=7`).
The orders 2 to 7 are solved one after the other. The optimal length for k marks is a lower bound for the distance
between any two marks of a longer ruler that have k - 2 marks between them.
"""

import gamspy as gp

ORDER = 7


def ruler(order, shorter):
    """Optimal length of a ruler with `order` marks; `shorter[k]` is the optimum for k marks."""
    m = gp.Container()
    mark = gp.Set(m, "mark", records=range(order), description="marks")
    i, j = gp.Alias(m, "i", mark), gp.Alias(m, "j", mark)
    d = gp.Set(m, "d", records=range(1, order**2 + 1), description="distances")
    pair = gp.Set(m, "pair", domain=[mark, mark], description="i is left of j")
    pair[i, j] = gp.Ord(i) < gp.Ord(j)
    position = gp.Variable(m, "position", type="positive", domain=mark)
    position.fx["0"] = 0
    position.up[mark] = order**2
    has = gp.Variable(m, "has", type="binary", domain=[mark, mark, d], description="the distance of i and j is d")
    least = [(a, b, shorter[b - a + 1]) for a in range(order) for b in range(a + 1, order) if b - a + 1 in shorter]
    bound = gp.Parameter(m, "bound", domain=[mark, mark], records=least)
    has.fx[i, j, d].where[d.val < bound[i, j]] = 0

    one = gp.Equation(m, "one", domain=[mark, mark])
    one[pair[i, j]] = gp.Sum(d, has[i, j, d]) == 1
    define = gp.Equation(m, "define", domain=[mark, mark])
    define[pair[i, j]] = position[j] - position[i] == gp.Sum(d, d.val * has[i, j, d])
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(pair[i, j], has[i, j, d]) <= 1
    equations = [one, define, different]
    last = str(order - 1)
    if order > 2:
        mirror = gp.Equation(m, "mirror", description="excludes the mirrored ruler")
        mirror[...] = position[last] - position[str(order - 2)] >= position["1"] + 1
        equations.append(mirror)
    model = gp.Model(m, "golomb", equations=equations, problem="MIP", sense="min", objective=1 * position[last])
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return round(model.objective_value), [round(v) for v in position.toDense()]


def solve():
    lengths, marks = {}, []
    for order in range(2, ORDER + 1):
        lengths[order], marks = ruler(order, lengths)
    return {"objective": lengths[ORDER], "marks": marks}


if __name__ == "__main__":
    print(solve())
