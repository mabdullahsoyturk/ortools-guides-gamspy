"""Draw a secret santa for twelve persons so that nobody gets a member of the own family (secret_santa.py).

Upstream lists all solutions, more than four million. They are counted here by family: the model enumerates the tables
k[a, b] with the number of persons of family a who are santa for somebody in family b. A table stands for
prod_a n[a]!^2 / prod_ab k[a, b]! draws. A second model finds one draw of persons.
"""

from math import factorial, prod

import _c_pool
import gamspy as gp

FAMILY = [1, 1, 1, 1, 2, 3, 3, 3, 3, 3, 4, 4]


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=[f"person{k}" for k in range(len(FAMILY))], description="persons")
    q = gp.Alias(m, "q", p)
    f = gp.Set(m, "f", records=[f"family{k}" for k in sorted(set(FAMILY))], description="families")
    g = gp.Alias(m, "g", f)
    member = gp.Set(m, "member", domain=[p, f], records=[(f"person{k}", f"family{v}") for k, v in enumerate(FAMILY)])

    draw = gp.Variable(m, "draw", type="binary", domain=[p, q], description="person p is santa for q")
    draw.fx[p, q].where[gp.Sum(f.where[member[p, f] & member[q, f]], 1)] = 0
    gives = gp.Equation(m, "gives", domain=p)
    gives[p] = gp.Sum(q, draw[p, q]) == 1
    receives = gp.Equation(m, "receives", domain=q)
    receives[q] = gp.Sum(p, draw[p, q]) == 1
    one_draw = gp.Model(m, "one_draw", equations=[gives, receives], problem="MIP", sense="feasibility")
    one_draw.solve()
    assert one_draw.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    santa_for = [int(row.argmax()) for row in draw.toDense()]
    assert sorted(santa_for) == list(range(len(FAMILY)))
    assert all(FAMILY[k] != FAMILY[v] for k, v in enumerate(santa_for))

    size = gp.Sum(member[p, f], 1)
    count = gp.Variable(m, "count", type="integer", domain=[f, g], description="santas from family f in family g")
    count.up[f, g] = len(FAMILY)
    count.fx[f, f] = 0
    family_gives = gp.Equation(m, "family_gives", domain=f)
    family_gives[f] = gp.Sum(g, count[f, g]) == size
    family_receives = gp.Equation(m, "family_receives", domain=f)
    family_receives[f] = gp.Sum(g, count[g, f]) == size
    tables = gp.Model(m, "family_tables", equations=[family_gives, family_receives], problem="MIP", sense="feasibility")
    found = [table for (table,) in _c_pool.enumerate_solutions(tables, count)]
    ways = prod(factorial(FAMILY.count(v)) ** 2 for v in set(FAMILY))
    n_solutions = sum(ways // prod(factorial(round(k)) for k in table.values()) for table in found)
    return {"n_solutions": n_solutions, "n_family_tables": len(found), "santa_for": santa_for}


if __name__ == "__main__":
    print(solve())
