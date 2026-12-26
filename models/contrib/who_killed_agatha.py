"""Who killed Agatha: a logic puzzle about hating and being richer (who_killed_agatha.py)."""

import _a_pool
import gamspy as gp

PEOPLE = ["agatha", "butler", "charles"]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=PEOPLE)
    j = gp.Alias(m, "j", i)
    murder = gp.Variable(m, "murder", type="binary", domain=[i, j], description="i killed j")
    hates = gp.Variable(m, "hates", type="binary", domain=[i, j])
    richer = gp.Variable(m, "richer", type="binary", domain=[i, j])

    one_murder = gp.Equation(m, "one_murder", description="there is one killer, and Agatha is the victim")
    one_murder[...] = gp.Sum(i, murder[i, "agatha"]) == 1
    murder.fx[i, j].where[~gp.math.same_as(j, "agatha")] = 0
    killer_hates = gp.Equation(m, "killer_hates", domain=[i, j])
    killer_hates[i, j] = murder[i, j] <= hates[i, j]
    killer_not_richer = gp.Equation(m, "killer_not_richer", domain=[i, j])
    killer_not_richer[i, j] = murder[i, j] <= 1 - richer[i, j]
    richer.fx[i, i] = 0
    one_is_richer = gp.Equation(m, "one_is_richer", domain=[i, j])
    one_is_richer[i, j].where[gp.Ord(i) < gp.Ord(j)] = richer[i, j] + richer[j, i] == 1
    charles = gp.Equation(m, "charles", domain=i, description="Charles hates nobody that Agatha hates")
    charles[i] = hates["agatha", i] + hates["charles", i] <= 1
    hates.fx["agatha", "charles"] = 1
    hates.fx["agatha", "agatha"] = 1
    hates.fx["agatha", "butler"] = 0
    butler_poorer = gp.Equation(m, "butler_poorer", domain=i, description="he hates everyone not richer than Agatha")
    butler_poorer[i] = hates["butler", i] >= 1 - richer[i, "agatha"]
    butler_same = gp.Equation(m, "butler_same", domain=i, description="he hates everyone that Agatha hates")
    butler_same[i] = hates["butler", i] >= hates["agatha", i]
    not_all = gp.Equation(m, "not_all", domain=i, description="nobody hates all three")
    not_all[i] = gp.Sum(j, hates[i, j]) <= 2
    model = gp.Model(m, "agatha", equations=m.getEquations(), problem="MIP", sense="feasibility")

    # Each solution lists the killer and the rows of the matrices hates and richer.
    solutions = []
    for killed, hated, rich in _a_pool.enumerate_solutions(model, murder, hates, richer):
        ((killer, _),) = killed
        rows = (" ".join("".join(str(int((a, b) in found)) for b in PEOPLE) for a in PEOPLE) for found in (hated, rich))
        solutions.append("; ".join([killer, *rows]))
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
