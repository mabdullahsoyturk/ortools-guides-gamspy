"""Line up seven people so that most wishes to stand next to somebody are met (photo_problem.py).

The second part finds all line-ups with the best number, as upstream does with a command line argument.
"""

import _c_pool
import gamspy as gp

PERSONS = ["Betty", "Chris", "Donald", "Fred", "Gary", "Mary", "Paul"]
WISHES = [
    *(("Betty", "Gary"), ("Betty", "Mary"), ("Chris", "Betty"), ("Chris", "Gary")),
    *(("Fred", "Mary"), ("Fred", "Donald"), ("Paul", "Fred"), ("Paul", "Donald")),
]


def solve():
    n = len(PERSONS)
    m = gp.Container()
    p = gp.Set(m, "p", records=range(1, n + 1), description="positions")
    i = gp.Set(m, "i", records=PERSONS, description="persons")
    j = gp.Alias(m, "j", i)
    wish = gp.Set(m, "wish", domain=[i, j], records=WISHES, description="i wants to stand next to j")
    x = gp.Variable(m, "x", type="binary", domain=[i, p], description="person i stands at position p")
    met = gp.Variable(m, "met", type="binary", domain=[i, j], description="wish is met")

    one_position = gp.Equation(m, "one_position", domain=i)
    one_position[i] = gp.Sum(p, x[i, p]) == 1
    one_person = gp.Equation(m, "one_person", domain=p)
    one_person[p] = gp.Sum(i, x[i, p]) == 1
    neighbour = gp.Equation(m, "neighbour", domain=[i, j, p])
    neighbour[wish[i, j], p] = met[i, j] + x[i, p] <= 1 + x[j, p.lag(1)] + x[j, p.lead(1)]
    mirror = gp.Equation(m, "mirror", description="symmetry: Fred stands left of Betty")
    mirror[...] = gp.Sum(p, p.val * (x["Betty", p] - x["Fred", p])) >= 1
    rules = [one_position, one_person, neighbour, mirror]
    total = gp.Sum(wish[i, j], met[i, j])
    model = gp.Model(m, "photo", equations=rules, problem="MIP", sense="max", objective=total)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    best = round(model.objective_value)

    fixed = gp.Equation(m, "fixed")
    fixed[...] = total == best
    every = gp.Model(m, "every", equations=[*rules, fixed], problem="MIP", sense="feasibility")
    rows = [sorted(s, key=lambda pair: int(pair[1])) for (s,) in _c_pool.enumerate_solutions(every, x)]
    return {"objective": best, "solutions": sorted(" ".join(name for name, _ in row) for row in rows)}


if __name__ == "__main__":
    print(solve())
