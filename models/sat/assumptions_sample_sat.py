"""Find a minimal set of conflicting assumptions (assumptions_sample_sat.py).

CP-SAT returns a sufficient set of assumptions for infeasibility as a by-product of the search. A MIP solver has no
such call, so a deletion filter is used: drop an assumption for good whenever the model stays infeasible without it.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=["x", "y", "z"], description="variables")
    c = gp.Set(m, "c", records=["a", "b", "c"], description="assumptions")
    j, k = gp.Alias(m, "j", v), gp.Alias(m, "k", v)
    greater = gp.Set(
        m,
        "greater",
        domain=[c, v, v],
        records=[("a", "x", "y"), ("b", "y", "z"), ("c", "z", "x")],
        description="assumption c states that the first variable is greater than the second",
    )
    val = gp.Variable(m, "val", type="integer", domain=v)
    val.up[v] = 10
    holds = gp.Variable(m, "holds", type="binary", domain=c)
    order = gp.Equation(m, "order", domain=[c, v, v])
    order[greater[c, j, k]] = val[j] >= val[k] + 1 - 11 * (1 - holds[c])
    model = gp.Model(m, "assumptions", equations=[order], problem="MIP", sense="feasibility")

    def feasible(assumed):
        holds.lo[c] = 0
        for name in assumed:
            holds.lo[name] = 1
        model.solve()
        if model.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible):
            return False
        assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
        return True

    core = ["a", "b", "c"]
    status = "FEASIBLE" if feasible(core) else "INFEASIBLE"
    for name in list(core):
        rest = [other for other in core if other != name]
        if not feasible(rest):
            core = rest
    return {"status": status, "sufficient_assumptions": core}


if __name__ == "__main__":
    print(solve())
