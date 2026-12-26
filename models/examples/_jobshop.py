"""Disjunctive (big-M) model of the job shop ft06, optionally with a minimum distance between jobs on a machine."""

import gamspy as gp

DURATIONS = [
    [1, 3, 6, 7, 3, 6],
    [8, 5, 10, 10, 10, 4],
    [5, 4, 8, 9, 1, 7],
    [5, 5, 5, 3, 8, 9],
    [9, 3, 5, 4, 3, 1],
    [3, 3, 9, 10, 4, 1],
]
MACHINES = [
    [2, 0, 1, 3, 5, 4],
    [1, 2, 4, 5, 0, 3],
    [2, 3, 5, 0, 1, 4],
    [1, 0, 2, 3, 4, 5],
    [2, 1, 4, 5, 0, 3],
    [1, 3, 5, 0, 4, 2],
]


def solve(distance, horizon):
    """`distance(a, b)` is the minimum time between jobs a and b on a machine."""
    size = range(6)
    m = gp.Container()
    j = gp.Set(m, "j", records=size, description="jobs")
    k = gp.Set(m, "k", records=size, description="position of a task in its job")
    r = gp.Set(m, "r", records=size, description="machines")
    a, b = gp.Alias(m, "a", j), gp.Alias(m, "b", j)
    ka, kb = gp.Alias(m, "ka", k), gp.Alias(m, "kb", k)
    on = gp.Set(m, "on", domain=[j, k, r], records=[(p, q, MACHINES[p][q]) for p in size for q in size])
    duration = gp.Parameter(m, "duration", domain=[j, k], records=[(p, q, DURATIONS[p][q]) for p in size for q in size])
    gap = gp.Parameter(m, "gap", domain=[j, j], records=[(p, q, distance(p, q)) for p in size for q in size])
    start = gp.Variable(m, "start", type="positive", domain=[j, k])
    start.up[j, k] = horizon - duration[j, k]
    first = gp.Variable(m, "first", type="binary", domain=[r, j, j], description="a is before b on machine r")
    makespan = gp.Variable(m, "makespan", type="positive")

    chain = gp.Equation(m, "chain", domain=[j, k])
    chain[j, k].where[gp.Ord(k) > 1] = start[j, k] >= start[j, k.lag(1)] + duration[j, k.lag(1)]
    pair = gp.Set(m, "pair", domain=[r, j, k, j, k], description="two tasks on the same machine")
    pair[r, a, ka, b, kb] = on[a, ka, r] & on[b, kb, r] & (gp.Ord(a) < gp.Ord(b))
    big_m = horizon + gap[a, b]
    a_first = gp.Equation(m, "a_first", domain=[r, j, k, j, k])
    a_first[pair[r, a, ka, b, kb]] = start[b, kb] >= start[a, ka] + duration[a, ka] + gap[a, b] - big_m * (
        1 - first[r, a, b]
    )
    b_first = gp.Equation(m, "b_first", domain=[r, j, k, j, k])
    b_first[pair[r, a, ka, b, kb]] = start[a, ka] >= start[b, kb] + duration[b, kb] + gap[a, b] - big_m * first[r, a, b]
    end = gp.Equation(m, "end", domain=j)
    end[j] = makespan >= start[j, "5"] + duration[j, "5"]
    model = gp.Model(
        m, "ft06", equations=[chain, a_first, b_first, end], problem="MIP", sense="min", objective=makespan
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value, 6)}
