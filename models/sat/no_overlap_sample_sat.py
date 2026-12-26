"""Three tasks on one machine that is closed at weekends (no_overlap_sample_sat.py).

The no-overlap constraint is written over all pairs of activities, where the weekends are activities with a fixed start.
"""

import gamspy as gp

HORIZON = 21
TASKS = {"task_0": 2, "task_1": 4, "task_2": 3}
WEEKENDS = {"weekend_0": (5, 2), "weekend_1": (12, 2), "weekend_2": (19, 2)}  # start, duration


def solve():
    m = gp.Container()
    a = gp.Set(m, "a", records=[*TASKS, *WEEKENDS], description="activities")
    t = gp.Set(m, "t", domain=a, records=list(TASKS), description="tasks")
    i, j = gp.Alias(m, "i", a), gp.Alias(m, "j", a)
    durations = TASKS | {k: d for k, (_, d) in WEEKENDS.items()}
    duration = gp.Parameter(m, "duration", domain=a, records=list(durations.items()))
    start = gp.Variable(m, "start", type="positive", domain=a)
    start.up[a] = HORIZON - duration[a]
    for name, (day, _) in WEEKENDS.items():
        start.fx[name] = day
    before = gp.Variable(m, "before", type="binary", domain=[a, a], description="i is processed before j")
    makespan = gp.Variable(m, "makespan", type="positive")

    pair = gp.Set(m, "pair", domain=[a, a])
    pair[i, j] = gp.Ord(i) < gp.Ord(j)
    i_first = gp.Equation(m, "i_first", domain=[a, a])
    i_first[pair[i, j]] = start[j] >= start[i] + duration[i] - HORIZON * (1 - before[i, j])
    j_first = gp.Equation(m, "j_first", domain=[a, a])
    j_first[pair[i, j]] = start[i] >= start[j] + duration[j] - HORIZON * before[i, j]
    end = gp.Equation(m, "end", domain=a)
    end[t[a]] = makespan >= start[a] + duration[a]

    model = gp.Model(m, "no_overlap", equations=[i_first, j_first, end], problem="MIP", sense="min", objective=makespan)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
