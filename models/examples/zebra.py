"""The zebra puzzle: five houses, who drinks water and who owns the zebra (zebra_sat.py)."""

import gamspy as gp

GROUPS = [
    ["red", "green", "yellow", "blue", "ivory"],
    ["englishman", "spaniard", "japanese", "ukrainian", "norwegian"],
    ["dog", "snails", "fox", "zebra", "horse"],
    ["tea", "coffee", "water", "milk", "fruit_juice"],
    ["old_gold", "kools", "chesterfields", "lucky_strike", "parliaments"],
]
SAME_HOUSE = [
    ("englishman", "red"),
    ("spaniard", "dog"),
    ("coffee", "green"),
    ("ukrainian", "tea"),
    ("old_gold", "snails"),
    ("kools", "yellow"),
    ("lucky_strike", "fruit_juice"),
    ("japanese", "parliaments"),
]
NEIGHBOURS = [("fox", "chesterfields"), ("horse", "kools"), ("norwegian", "blue")]


def solve():
    m = gp.Container()
    h = gp.Set(m, "h", records=range(1, 6), description="houses from left to right")
    g = gp.Set(m, "g", records=["color", "nation", "pet", "drink", "cigarette"], description="groups of attributes")
    a = gp.Set(m, "a", records=[name for group in GROUPS for name in group], description="attributes")
    b = gp.Alias(m, "b", a)
    belongs = gp.Set(m, "belongs", domain=[g, a], records=[(k, n) for k, x in zip(g.toList(), GROUPS) for n in x])
    same = gp.Set(m, "same", domain=[a, a], records=SAME_HOUSE)
    neighbour = gp.Set(m, "neighbour", domain=[a, a], records=NEIGHBOURS)
    x = gp.Variable(m, "x", type="binary", domain=[a, h], description="attribute a is in house h")
    x.fx["milk", "3"] = 1
    x.fx["norwegian", "1"] = 1

    one_house = gp.Equation(m, "one_house", domain=a)
    one_house[a] = gp.Sum(h, x[a, h]) == 1
    one_of_group = gp.Equation(m, "one_of_group", domain=[g, h])
    one_of_group[g, h] = gp.Sum(belongs[g, a], x[a, h]) == 1
    together = gp.Equation(m, "together", domain=[a, a, h])
    together[same[a, b], h] = x[a, h] == x[b, h]
    right_of = gp.Equation(m, "right_of", domain=h)
    right_of[h] = x["green", h] == x["ivory", h.lag(1)]
    next_to = gp.Equation(m, "next_to", domain=[a, a, h])
    next_to[neighbour[a, b], h] = x[a, h] <= x[b, h.lag(1)] + x[b, h.lead(1)]

    model = gp.Model(m, "zebra", equations=m.getEquations(), problem="MIP", sense="feasibility")
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    house = {name: int(row.argmax()) + 1 for name, row in zip(a.toList(), x.toDense())}
    nation_in = {house[name]: name for name in GROUPS[1]}
    return {"drinks_water": nation_in[house["water"]], "owns_zebra": nation_in[house["zebra"]], "house": house}


if __name__ == "__main__":
    print(solve())
