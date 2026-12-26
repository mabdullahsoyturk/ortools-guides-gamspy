"""All ways to give nine vendors a day schedule so that the hourly traffic is covered (vendor_scheduling_sat.py).

Vendors are identical (upstream orders their schedules), so a solution is the number of vendors with each schedule. A
binary per schedule and number lets every solution that was found be excluded by one constraint.
"""

import gamspy as gp

TRAFFIC = [100, 500, 100, 200, 320, 300, 200, 220, 300, 120]
VENDORS, CAPACITY = 9, 100
SCHEDULES = [
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 1],
    [1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 1, 1, 1],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
]


def solve(max_solutions=100):
    m = gp.Container()
    h = gp.Set(m, "h", records=range(len(TRAFFIC)), description="hours")
    s = gp.Set(m, "s", records=[f"schedule{k}" for k in range(len(SCHEDULES))], description="day schedules")
    n = gp.Set(m, "n", records=[f"n{k}" for k in range(VENDORS + 1)], description="number of vendors")
    traffic = gp.Parameter(m, "traffic", domain=h, records=list(enumerate(TRAFFIC)))
    hours = [(f"schedule{k}", hour) for k, row in enumerate(SCHEDULES) for hour, works in enumerate(row) if works]
    works = gp.Set(m, "works", domain=[s, h], records=hours)
    x = gp.Variable(m, "x", type="binary", domain=[s, n], description="n vendors have schedule s")

    one_number = gp.Equation(m, "one_number", domain=s)
    one_number[s] = gp.Sum(n, x[s, n]) == 1
    number = gp.Ord(n) - 1
    everyone = gp.Equation(m, "everyone")
    everyone[...] = gp.Sum([s, n], number * x[s, n]) == VENDORS
    cover = gp.Equation(m, "cover", domain=h)
    cover[h] = CAPACITY * gp.Sum(gp.Domain(works[s, h], n), number * x[s, n]) >= traffic[h]

    f = gp.Set(m, "f", records=[f"found{k}" for k in range(max_solutions)], description="solutions found so far")
    found = gp.Set(m, "found", domain=[f, s, n])
    exclude = gp.Equation(m, "exclude", domain=f)
    exclude[f].where[gp.Sum(found[f, s, n], 1)] = gp.Sum(found[f, s, n], x[s, n]) <= len(SCHEDULES) - 1

    solutions = []
    while True:
        equations = [one_number, everyone, cover, *([exclude] if solutions else [])]
        model = gp.Model(m, "vendors", equations=equations, problem="MIP", sense="feasibility")
        model.solve()
        if model.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible):
            return {"solutions": sorted(solutions)}
        assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
        solutions.append([int(row.argmax()) for row in x.toDense()])
        found.setRecords(
            [(f"found{q}", f"schedule{k}", f"n{v}") for q, row in enumerate(solutions) for k, v in enumerate(row)]
        )


if __name__ == "__main__":
    print(solve())
