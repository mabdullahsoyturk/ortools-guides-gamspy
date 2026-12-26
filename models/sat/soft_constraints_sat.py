"""An infeasible cycle x > y > z > x and three ways to soften it (soft_constraints_sat.py).

Violating x > y costs 1 and violating y > z costs 2, as a fixed cost, per unit, or per squared unit. The third
constraint is always enforced.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=["x", "y", "z"], description="variables")
    c = gp.Set(m, "c", records=["a", "b", "c"], description="constraints")
    j, k = gp.Alias(m, "j", v), gp.Alias(m, "k", v)
    greater = gp.Set(m, "greater", domain=[c, v, v], records=[("a", "x", "y"), ("b", "y", "z"), ("c", "z", "x")])
    weight = gp.Parameter(m, "weight", domain=c, records=[("a", 1), ("b", 2)])
    val = gp.Variable(m, "val", type="integer", domain=v)
    val.up[v] = 10
    enforced = gp.Variable(m, "enforced", type="binary", domain=c)
    enforced.fx["c"] = 1
    violation = gp.Variable(m, "violation", type="integer", domain=c)
    violation.up[c] = 10
    violation.fx["c"] = 0

    hard = gp.Equation(m, "hard", domain=[c, v, v])
    hard[greater[c, j, k]] = val[j] >= val[k] + 1
    if_enforced = gp.Equation(m, "if_enforced", domain=[c, v, v])
    if_enforced[greater[c, j, k]] = val[j] >= val[k] + 1 - 11 * (1 - enforced[c])
    soft = gp.Equation(m, "soft", domain=[c, v, v])
    soft[greater[c, j, k]] = val[j] >= val[k] + 1 - violation[c]

    infeasible = gp.Model(m, "infeasible", equations=[hard], problem="MIP", sense="feasibility")
    infeasible.solve()
    assert infeasible.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible)

    def optimize(name, equation, problem, sense, objective):
        model = gp.Model(m, name, equations=[equation], problem=problem, sense=sense, objective=objective)
        model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        return model.objective_value

    squares = gp.Sum(c, weight[c] * gp.math.sqr(violation[c]))
    return {
        "hard_model": "INFEASIBLE",
        "enforcement_literals": optimize("literals", if_enforced, "MIP", "max", gp.Sum(c, weight[c] * enforced[c])),
        "linear_violations": optimize("linear", soft, "MIP", "min", gp.Sum(c, weight[c] * violation[c])),
        "quadratic_violations": optimize("quadratic", soft, "MIQCP", "min", squares),
    }


if __name__ == "__main__":
    print(solve())
