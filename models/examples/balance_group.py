"""Split 100 coloured items into ten groups with nearly equal sums (balance_group_sat.py).

If a colour appears in a group, at least four items of the group have it.
"""

import gamspy as gp

GROUPS, ITEMS, COLORS, MIN_PER_COLOR = 10, 100, 3, 4
VALUES = [1 + i + i * i // 200 for i in range(ITEMS)]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(ITEMS), description="items")
    g = gp.Set(m, "g", records=range(GROUPS), description="groups")
    c = gp.Set(m, "c", records=range(COLORS), description="colours")
    color = gp.Set(m, "color", domain=[i, c], records=[(k, k % COLORS) for k in range(ITEMS)])
    value = gp.Parameter(m, "value", domain=i, records=list(enumerate(VALUES)))
    average = sum(VALUES) // GROUPS
    x = gp.Variable(m, "x", type="binary", domain=[i, g], description="item i is in group g")
    present = gp.Variable(m, "present", type="binary", domain=[c, g], description="colour c is in group g")
    epsilon = gp.Variable(m, "epsilon", type="integer", description="largest distance to the average")
    epsilon.up = 550

    size = gp.Equation(m, "size", domain=g)
    size[g] = gp.Sum(i, x[i, g]) == ITEMS // GROUPS
    once = gp.Equation(m, "once", domain=i)
    once[i] = gp.Sum(g, x[i, g]) == 1
    above = gp.Equation(m, "above", domain=g)
    above[g] = gp.Sum(i, value[i] * x[i, g]) <= average + epsilon
    below = gp.Equation(m, "below", domain=g)
    below[g] = gp.Sum(i, value[i] * x[i, g]) >= average - epsilon
    at_most = gp.Equation(m, "at_most", domain=[c, g])
    at_most[c, g] = gp.Sum(color[i, c], x[i, g]) <= ITEMS // GROUPS * present[c, g]
    at_least = gp.Equation(m, "at_least", domain=[c, g])
    at_least[c, g] = gp.Sum(color[i, c], x[i, g]) >= MIN_PER_COLOR * present[c, g]
    model = gp.Model(
        m,
        "groups",
        equations=[size, once, above, below, at_most, at_least],
        problem="MIP",
        sense="min",
        objective=epsilon,
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
