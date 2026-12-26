"""Secret santa with a history: maximize the years since the same person was drawn last (secret_santa2.py).

Nobody draws the spouse or the person of last year. Both upstream instances are solved, eight persons and the same
eight with a ninth who has no spouse. A person never drawn before counts as n + 1 years.
"""

import gamspy as gp

NAMES = ["Noah", "Ava", "Ryan", "Mia", "Ella", "John", "Lily", "Evan", "Single"]
COUPLES = [("Noah", "Ava"), ("Ryan", "Mia"), ("Ella", "John"), ("Lily", "Evan")]
YEARS = [  # years since the last draw, 0: never (or the person itself)
    [0, 0, 3, 0, 1, 4, 0, 2, 2],
    [0, 0, 4, 2, 0, 3, 0, 1, 1],
    [0, 2, 0, 0, 1, 0, 3, 4, 4],
    [0, 1, 0, 0, 2, 0, 3, 4, 3],
    [0, 4, 0, 3, 0, 0, 1, 2, 0],
    [1, 4, 3, 0, 0, 0, 2, 0, 0],
    [0, 3, 0, 2, 4, 1, 0, 0, 0],
    [4, 0, 3, 1, 0, 2, 0, 0, 0],
    [1, 2, 3, 4, 0, 2, 0, 0, 0],
]


def draw(n):
    m = gp.Container()
    p = gp.Set(m, "p", records=NAMES[:n], description="persons")
    q = gp.Alias(m, "q", p)
    distances = [(NAMES[a], NAMES[b], YEARS[a][b] or n + 1) for a in range(n) for b in range(n) if a != b]
    distance = gp.Parameter(m, "distance", domain=[p, q], records=distances)
    couple = gp.Set(m, "couple", domain=[p, q], records=COUPLES)
    x = gp.Variable(m, "x", type="binary", domain=[p, q], description="person p is santa for q")
    x.fx[p, q].where[(distance[p, q] <= 1) | couple[p, q] | couple[q, p]] = 0
    gives = gp.Equation(m, "gives", domain=p)
    gives[p] = gp.Sum(q, x[p, q]) == 1
    receives = gp.Equation(m, "receives", domain=q)
    receives[q] = gp.Sum(p, x[p, q]) == 1
    total = gp.Sum([p, q], distance[p, q] * x[p, q])
    model = gp.Model(m, "santa", equations=m.getEquations(), problem="MIP", sense="max", objective=total)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    return {"objective": draw(len(NAMES) - 1), "objective_with_single": draw(len(NAMES))}


if __name__ == "__main__":
    print(solve())
