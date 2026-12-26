"""Disjunctive (big-M) job shop model: minimize the makespan."""

import gamspy as gp


def solve(jobs, maintenance=None):
    """`jobs` is a list of jobs, each a list of (machine, duration); `maintenance` maps machines to (start, end)."""
    horizon = sum(d for job in jobs for _, d in job)
    tasks = {f"j{a}t{b}": (a, machine, d) for a, job in enumerate(jobs) for b, (machine, d) in enumerate(job)}
    closed = {f"closed{machine}": (None, machine, end - start) for machine, (start, end) in (maintenance or {}).items()}
    activities = tasks | closed
    names = list(activities)

    m = gp.Container()
    a = gp.Set(m, "a", records=names, description="activities: tasks and maintenance")
    t = gp.Set(m, "t", domain=a, records=list(tasks), description="tasks")
    i, j = gp.Alias(m, "i", a), gp.Alias(m, "j", a)
    duration = gp.Parameter(m, "duration", domain=a, records=[(k, v[2]) for k, v in activities.items()])
    next_task = gp.Set(
        m,
        "next_task",
        domain=[a, a],
        records=[(p, q) for p, q in zip(tasks, list(tasks)[1:]) if tasks[p][0] == tasks[q][0]],
        description="consecutive tasks of a job",
    )
    pair = gp.Set(
        m,
        "pair",
        domain=[a, a],
        records=[(p, q) for n, p in enumerate(names) for q in names[n + 1 :] if activities[p][1] == activities[q][1]],
        description="pairs of activities on the same machine",
    )
    start = gp.Variable(m, "start", type="positive", domain=a)
    start.up[a] = horizon - duration[a]
    for machine, (first, _) in (maintenance or {}).items():
        start.fx[f"closed{machine}"] = first
    before = gp.Variable(m, "before", type="binary", domain=[a, a], description="i is processed before j")
    makespan = gp.Variable(m, "makespan", type="positive")
    makespan.up = horizon

    precedence = gp.Equation(m, "precedence", domain=[a, a])
    precedence[next_task[i, j]] = start[j] >= start[i] + duration[i]
    i_first = gp.Equation(m, "i_first", domain=[a, a])
    i_first[pair[i, j]] = start[j] >= start[i] + duration[i] - horizon * (1 - before[i, j])
    j_first = gp.Equation(m, "j_first", domain=[a, a])
    j_first[pair[i, j]] = start[i] >= start[j] + duration[j] - horizon * before[i, j]
    end = gp.Equation(m, "end", domain=a)
    end[t[a]] = makespan >= start[a] + duration[a]

    model = gp.Model(
        m, "jobshop", equations=[precedence, i_first, j_first, end], problem="MIP", sense="min", objective=makespan
    )
    model.solve(options=gp.Options(relative_optimality_gap=0, threads=4))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value
