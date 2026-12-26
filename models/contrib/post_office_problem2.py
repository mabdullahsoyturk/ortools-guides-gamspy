"""Weekly post office shifts of five days in a row at least cost (post_office_problem2.py).

`x[d]` is documented upstream as the number of workers who start on day d, and the costs (100 per day, 100 more for a
Saturday, 200 more for a Sunday) match that. The staffing constraints of the script, however, count the workers of
d, d+1, ..., d+4 for day d, which is right for the last day of a shift and not for the first one. `objective` is the
optimum of the script; `objective_start_day` uses the workers of d-4, ..., d instead.
"""

import gamspy as gp

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
NEED = [17, 13, 15, 19, 14, 16, 11]
COST = [500, 600, 800, 800, 800, 800, 700]


def solve():
    m = gp.Container()
    d = gp.Set(m, "d", records=DAYS, description="days")
    need = gp.Parameter(m, "need", domain=d, records=list(zip(DAYS, NEED)))
    cost = gp.Parameter(m, "cost", domain=d, records=list(zip(DAYS, COST)))
    x = gp.Variable(m, "x", type="integer", domain=d, description="number of workers per shift")
    x.up[d] = 100
    total_cost = gp.Sum(d, cost[d] * x[d])
    as_upstream = gp.Equation(m, "as_upstream", domain=d)
    as_upstream[d] = sum(x[d.lead(k, "circular")] for k in range(5)) >= need[d]
    start_day = gp.Equation(m, "start_day", domain=d)
    start_day[d] = sum(x[d.lag(k, "circular")] for k in range(5)) >= need[d]
    result = {}
    for key, staffing in (("objective", as_upstream), ("objective_start_day", start_day)):
        model = gp.Model(m, "m_" + key, equations=[staffing], problem="MIP", sense="min", objective=total_cost)
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        result[key] = model.objective_value
        result[key.replace("objective", "x")] = [round(level) for level in x.toDict().values()]
    return result


if __name__ == "__main__":
    print(solve())
