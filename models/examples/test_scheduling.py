"""Schedule tests under the power limits of two supplies (test_scheduling_sat.py).

Time-indexed model with slots of 10 time units; all test times are multiples of 10. The operators only determine the
power supply: upstream allows an operator to run several tests at once.
"""

import gamspy as gp

TESTS = {  # supply, time, power
    "T1": ("S1", 300, 200),
    "T2": ("S1", 150, 40),
    "T3": ("S2", 100, 65),
    "T4": ("S2", 250, 150),
    "T5": ("S2", 210, 140),
}
MAX_POWER = {"S1": 230, "S2": 210}
SLOT = 10


def solve():
    slots = sum(time for _, time, _ in TESTS.values()) // SLOT
    m = gp.Container()
    j = gp.Set(m, "j", records=list(TESTS), description="tests")
    p = gp.Set(m, "p", records=list(MAX_POWER), description="power supplies")
    t = gp.Set(m, "t", records=range(slots), description="time slots")
    s = gp.Alias(m, "s", t)
    length = gp.Parameter(m, "length", domain=j, records=[(n, v[1] // SLOT) for n, v in TESTS.items()])
    power = gp.Parameter(m, "power", domain=[j, p], records=[(n, v[0], v[2]) for n, v in TESTS.items()])
    limit = gp.Parameter(m, "limit", domain=p, records=list(MAX_POWER.items()))
    x = gp.Variable(m, "x", type="binary", domain=[j, t], description="test j starts in slot t")
    makespan = gp.Variable(m, "makespan", type="positive")
    once = gp.Equation(m, "once", domain=j)
    once[j] = gp.Sum(t.where[t.val + length[j] <= slots], x[j, t]) == 1
    supply = gp.Equation(m, "supply", domain=[p, t])
    running = (s.val <= t.val) & (s.val > t.val - length[j])
    supply[p, t] = gp.Sum(gp.Domain(j, s).where[running], power[j, p] * x[j, s]) <= limit[p]
    end = gp.Equation(m, "end", domain=j)
    end[j] = makespan >= SLOT * (gp.Sum(t, t.val * x[j, t]) + length[j])
    model = gp.Model(m, "tests", equations=[once, supply, end], problem="MIP", sense="min", objective=makespan)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
