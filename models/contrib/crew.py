"""Staff ten flights from twenty flight attendants who differ in gender and languages (crew.py).

Every flight needs a number of attendants in total and per attribute, and an attendant has two flights off after each
flight. There is no objective; `solve` checks the rules on the solution once more in Python.
"""

import gamspy as gp

ATTRIBUTES = ["steward", "hostess", "french", "spanish", "german"]
STAFF = {
    "Tom": [1, 0, 0, 0, 1],
    "David": [1, 0, 0, 0, 0],
    "Jeremy": [1, 0, 0, 0, 1],
    "Ron": [1, 0, 0, 0, 0],
    "Joe": [1, 0, 0, 1, 0],
    "Bill": [1, 0, 1, 1, 0],
    "Fred": [1, 0, 0, 1, 0],
    "Bob": [1, 0, 0, 0, 0],
    "Mario": [1, 0, 0, 1, 1],
    "Ed": [1, 0, 0, 0, 0],
    "Carol": [0, 1, 0, 0, 0],
    "Janet": [0, 1, 0, 0, 0],
    "Tracy": [0, 1, 0, 0, 0],
    "Marilyn": [0, 1, 0, 1, 1],
    "Carolyn": [0, 1, 0, 0, 0],
    "Cathy": [0, 1, 0, 0, 0],
    "Inez": [0, 1, 1, 1, 1],
    "Jean": [0, 1, 1, 0, 0],
    "Heather": [0, 1, 0, 1, 1],
    "Juliet": [0, 1, 1, 0, 0],
}
REQUIRED = [  # total, then per attribute
    [4, 1, 1, 1, 1, 1],
    [5, 1, 1, 1, 1, 1],
    [5, 1, 1, 1, 1, 1],
    [6, 2, 2, 1, 1, 1],
    [7, 3, 3, 1, 1, 1],
    [4, 1, 1, 1, 1, 1],
    [5, 1, 1, 1, 1, 1],
    [6, 1, 1, 1, 1, 1],
    [6, 2, 2, 1, 1, 1],
    [7, 3, 3, 1, 1, 1],
]


def solve():
    m = gp.Container()
    f = gp.Set(m, "f", records=range(1, len(REQUIRED) + 1), description="flights")
    p = gp.Set(m, "p", records=list(STAFF), description="attendants")
    a = gp.Set(m, "a", records=ATTRIBUTES, description="attributes")
    owned = [(name, key) for name, row in STAFF.items() for key, v in zip(ATTRIBUTES, row) if v]
    has = gp.Set(m, "has", domain=[p, a], records=owned)
    size = gp.Parameter(m, "size", domain=f, records=[(k, row[0]) for k, row in enumerate(REQUIRED, start=1)])
    needs = [(k, key, v) for k, row in enumerate(REQUIRED, start=1) for key, v in zip(ATTRIBUTES, row[1:])]
    need = gp.Parameter(m, "need", domain=[f, a], records=needs)
    crew = gp.Variable(m, "crew", type="binary", domain=[f, p], description="attendant p is on flight f")
    works = gp.Variable(m, "works", type="binary", domain=p, description="attendant p has a flight")
    num_working = gp.Variable(m, "num_working", type="positive")

    crew_size = gp.Equation(m, "crew_size", domain=f)
    crew_size[f] = gp.Sum(p, crew[f, p]) == size[f]
    skills = gp.Equation(m, "skills", domain=[f, a])
    skills[f, a] = gp.Sum(has[p, a], crew[f, p]) >= need[f, a]
    rest = gp.Equation(m, "rest", domain=[f, p], description="at most one of three consecutive flights")
    rest[f, p].where[gp.Ord(f) <= gp.Card(f) - 2] = crew[f, p] + crew[f.lead(1), p] + crew[f.lead(2), p] <= 1
    working = gp.Equation(m, "working", domain=[f, p])
    working[f, p] = crew[f, p] <= works[p]
    idle = gp.Equation(m, "idle", domain=p)
    idle[p] = works[p] <= gp.Sum(f, crew[f, p])
    count = gp.Equation(m, "count")
    count[...] = num_working == gp.Sum(p, works[p])
    model = gp.Model(m, "airline", equations=m.getEquations(), problem="MIP", sense="feasibility")
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)

    levels = crew.toDense()
    flights = [[name for name, v in zip(STAFF, row) if v > 0.5] for row in levels]
    for names, row in zip(flights, REQUIRED):
        assert all(sum(STAFF[name][k] for name in names) >= v for k, v in enumerate(row[1:]))
    assert not any(set(flights[k]) & (set(flights[k - 1]) | set(flights[k - 2])) for k in range(2, len(flights)))
    assert len(set(flights[0]) & set(flights[1])) == 0
    assert round(num_working.toValue()) == len(set().union(*flights))
    return {"crew_sizes": [len(names) for names in flights], "flights": flights}


if __name__ == "__main__":
    print(solve())
