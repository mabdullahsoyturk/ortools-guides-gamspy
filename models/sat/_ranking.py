"""Tasks, makespan and objective shared by both ranking samples."""

import gamspy as gp

HORIZON, NUM_TASKS = 100, 4


def build():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(NUM_TASKS), description="tasks; the first two are mandatory")
    duration = gp.Parameter(m, "duration", domain=t, records=[(k, k + 1) for k in range(NUM_TASKS)])
    start = gp.Variable(m, "start", type="positive", domain=t)
    start.up[t] = HORIZON
    presence = gp.Variable(m, "presence", type="binary", domain=t)
    presence.lo[t].where[gp.Ord(t) <= NUM_TASKS // 2] = 1
    rank = gp.Variable(m, "rank", type="free", domain=t, description="position in the sequence, -1 if not performed")
    rank.lo[t] = -1
    rank.up[t] = NUM_TASKS - 1
    makespan = gp.Variable(m, "makespan", type="positive")
    makespan.up = HORIZON

    rank_order = gp.Equation(m, "rank_order", description="task 0 is ranked before task 1")
    rank_order[...] = rank["0"] + 1 <= rank["1"]
    end = gp.Equation(m, "end", domain=t)
    end[t] = start[t] + duration[t] <= makespan + (HORIZON + duration[t]) * (1 - presence[t])
    return m, t, duration, start, presence, rank, makespan, [rank_order, end]


def solve(m, t, presence, rank, makespan, equations):
    model = gp.Model(
        m,
        "ranking",
        equations=equations,
        problem="MIP",
        sense="min",
        objective=2 * makespan - 7 * gp.Sum(t, presence[t]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": model.objective_value,
        "makespan": float(makespan.toValue()),
        "ranks": [round(v) for v in rank.toDense()],
    }
