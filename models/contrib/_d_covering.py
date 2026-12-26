"""Set covering and set partitioning over 0/1 choices, shared by the covering models."""

import gamspy as gp


def solve_covering(covers, cost=None, exactly_once=False):
    """Choose alternatives of least total cost such that every element is covered at least (or exactly) once.

    `covers` maps each alternative to its elements, `cost` maps alternatives to costs (default 1 each).
    Return the optimal value and the sorted list of the chosen alternatives.
    """
    m = gp.Container()
    s = gp.Set(m, "s", records=list(covers), description="alternatives")
    e = gp.Set(m, "e", records=sorted({k for elements in covers.values() for k in elements}), description="elements")
    has = gp.Set(m, "has", domain=[s, e], records=[(a, k) for a, elements in covers.items() for k in elements])
    c = gp.Parameter(m, "c", domain=s, records=[(a, cost[a] if cost else 1) for a in covers])
    x = gp.Variable(m, "x", type="binary", domain=s, description="1 if the alternative is chosen")
    cover = gp.Equation(m, "cover", domain=e)
    times = gp.Sum(has[s, e], x[s])
    cover[e] = times == 1 if exactly_once else times >= 1
    model = gp.Model(m, "covering", equations=[cover], problem="MIP", sense="min", objective=gp.Sum(s, c[s] * x[s]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    levels = x.toDict()
    return model.objective_value, [a for a in covers if levels.get(str(a), 0) > 0.5]
