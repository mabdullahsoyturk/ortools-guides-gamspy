"""Resource-constrained project scheduling of the PSPLIB instance j301_1 (rcpsp_sat.py).

Upstream reads many variants of the problem. This is the basic one: 30 tasks with one mode, four renewable resources and
precedences. Time-indexed model with time windows from the precedence graph.
"""

import re

import gamspy as gp
from _psplib_file import fetch


def read():
    """Successors, (duration, demands) per task and capacities of a PSPLIB file."""
    sections = re.split(r"\*{20,}\n", fetch("ortools/scheduling/testdata/j301_1.sm").read_text())

    def numbers(title):
        text = next(part for part in sections if part.startswith(title))
        lines = [line.split() for line in text.splitlines()]
        return [[int(v) for v in line] for line in lines if line and all(v.isdigit() for v in line)]

    successors = {row[0]: row[3:] for row in numbers("PRECEDENCE")}
    tasks = {row[0]: (row[2], row[3:]) for row in numbers("REQUESTS")}
    return successors, tasks, numbers("RESOURCEAVAILABILITIES")[0]


def solve():
    successors, tasks, capacities = read()
    # A schedule that always starts the next possible task gives a horizon.
    usage, finish = {}, {}
    for task, (duration, demands) in tasks.items():
        start = max((finish[p] for p in finish if task in successors[p]), default=0)
        while any(
            usage.get((k, t), 0) + q > capacities[k]
            for t in range(start, start + duration)
            for k, q in enumerate(demands)
        ):
            start += 1
        for t in range(start, start + duration):
            for k, q in enumerate(demands):
                usage[k, t] = usage.get((k, t), 0) + q
        finish[task] = start + duration
    horizon = max(finish.values())
    earliest, tail = {}, {}
    for task in tasks:
        earliest[task] = max((earliest[p] + tasks[p][0] for p in earliest if task in successors[p]), default=0)
    for task in reversed(tasks):
        tail[task] = tasks[task][0] + max((tail[s] for s in successors[task]), default=0)

    m = gp.Container()
    t = gp.Set(m, "t", records=range(horizon + 1), description="time")
    s = gp.Alias(m, "s", t)
    j = gp.Set(m, "j", records=[f"j{task}" for task in tasks], description="tasks")
    k = gp.Alias(m, "k", j)
    r = gp.Set(m, "r", records=[f"R{n}" for n in range(1, len(capacities) + 1)], description="resources")
    before = gp.Set(m, "before", domain=[j, j], records=[(f"j{a}", f"j{b}") for a in tasks for b in successors[a]])
    duration = gp.Parameter(m, "duration", domain=j, records=[(f"j{a}", v[0]) for a, v in tasks.items()])
    demand = gp.Parameter(
        m,
        "demand",
        domain=[j, r],
        records=[(f"j{a}", f"R{n}", q) for a, v in tasks.items() for n, q in enumerate(v[1], 1)],
    )
    capacity = gp.Parameter(m, "capacity", domain=r, records=[(f"R{n}", q) for n, q in enumerate(capacities, 1)])
    window = gp.Set(
        m,
        "window",
        domain=[j, t],
        records=[(f"j{a}", time) for a in tasks for time in range(earliest[a], horizon - tail[a] + 1)],
        description="possible start times",
    )
    x = gp.Variable(m, "x", type="binary", domain=[j, t], description="task j starts at t")

    once = gp.Equation(m, "once", domain=j)
    once[j] = gp.Sum(window[j, t], x[j, t]) == 1
    # Disaggregated: if j has not finished by time t, its successor k has not started by then.
    order = gp.Equation(m, "order", domain=[j, j, t])
    order[before[j, k], t] = gp.Sum(window[k, s].where[s.val <= t.val], x[k, s]) <= gp.Sum(
        window[j, s].where[s.val <= t.val - duration[j]], x[j, s]
    )
    resource = gp.Equation(m, "resource", domain=[r, t])
    running = (s.val <= t.val) & (s.val > t.val - duration[j])
    resource[r, t] = gp.Sum(window[j, s].where[running], demand[j, r] * x[j, s]) <= capacity[r]
    last = f"j{max(tasks)}"  # dummy task without successors
    model = gp.Model(
        m,
        "rcpsp",
        equations=[once, order, resource],
        problem="MIP",
        sense="min",
        objective=gp.Sum(window[last, t], t.val * x[last, t]),
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
