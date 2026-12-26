"""Length and duration limits on runs of tasks of the same type (sequences_in_no_overlap_sample_sat.py).

Runs of type A have 1 to 3 tasks and at most 10 time units, with a penalty of 1 per unit above 6. Runs of type B have
exactly 2 tasks and at most 7 time units.
"""

import _circuit
import gamspy as gp

TASKS = [(5, "A"), (6, "A"), (7, "A"), (2, "A"), (3, "A")]
TASKS += [(5, "B"), (2, "B"), (3, "B"), (1, "B"), (4, "B"), (3, "B"), (6, "B"), (2, "B")]
MIN_LENGTH = {"A": 1, "B": 2}
MAX_LENGTH = {"A": 3, "B": 2}
SOFT_MAX = {"A": 6, "B": 7}
PENALTY = {"A": 1, "B": 0}
HARD_MAX = {"A": 10, "B": 7}


def solve():
    horizon = sum(d for d, _ in TASKS)
    m = gp.Container()
    t = gp.Set(m, "t", records=range(len(TASKS)), description="tasks")

    def by_task(name, value):
        return gp.Parameter(m, name, domain=t, records=[(k, value(*task)) for k, task in enumerate(TASKS)])

    duration = by_task("duration", lambda d, kind: d)
    is_a = by_task("is_a", lambda d, kind: int(kind == "A"))
    min_length = by_task("min_length", lambda d, kind: MIN_LENGTH[kind])
    max_length = by_task("max_length", lambda d, kind: MAX_LENGTH[kind])
    soft_max = by_task("soft_max", lambda d, kind: SOFT_MAX[kind])
    hard_max = by_task("hard_max", lambda d, kind: HARD_MAX[kind])
    penalty = by_task("penalty", lambda d, kind: PENALTY[kind])

    start = gp.Variable(m, "start", type="positive", domain=t)
    start.up[t] = horizon - duration[t]
    length = gp.Variable(m, "length", type="positive", domain=t, description="tasks in the run up to and including t")
    length.lo[t] = 1
    length.up[t] = max_length[t]
    cumul = gp.Variable(m, "cumul", type="positive", domain=t, description="duration of the run up to and including t")
    cumul.lo[t] = duration[t]
    cumul.up[t] = hard_max[t]
    excess = gp.Variable(m, "excess", type="positive", domain=t, description="part of t above the soft limit")
    whole = gp.Variable(m, "whole", type="binary", domain=t, description="t lies entirely above the soft limit")

    i, j, first, last, follows, degree = _circuit.build(m, t)
    after = _circuit.start_after(m, i, j, follows, start, duration, horizon)
    same = gp.Set(m, "same", domain=[t, t], description="different tasks of the same type")
    same[i, j] = ~i.sameAs(j) & (is_a[i] == is_a[j])
    # A run ends at i if i is the last task or is followed by a task of the other type.
    run_ends = last[i] + gp.Sum(j.where[is_a[i] != is_a[j]], follows[i, j])
    # A run starts at j if j is the first task or follows a task of the other type.
    run_starts = first[j] + gp.Sum(i.where[is_a[i] != is_a[j]], follows[i, j])

    shortest = gp.Equation(m, "shortest", domain=t)
    shortest[i] = length[i] >= 1 + (min_length[i] - 1) * run_ends
    reset_length = gp.Equation(m, "reset_length", domain=t)
    reset_length[j] = length[j] <= max_length[j] - (max_length[j] - 1) * run_starts
    reset_cumul = gp.Equation(m, "reset_cumul", domain=t)
    reset_cumul[j] = cumul[j] <= hard_max[j] - (hard_max[j] - duration[j]) * run_starts
    length_up = gp.Equation(m, "length_up", domain=[t, t])
    length_up[same[i, j]] = length[j] >= length[i] + 1 - max_length[i] * (1 - follows[i, j])
    length_down = gp.Equation(m, "length_down", domain=[t, t])
    length_down[same[i, j]] = length[j] <= length[i] + 1 + max_length[i] * (1 - follows[i, j])
    cumul_up = gp.Equation(m, "cumul_up", domain=[t, t])
    cumul_up[same[i, j]] = cumul[j] >= cumul[i] + duration[j] - hard_max[i] * (1 - follows[i, j])
    cumul_down = gp.Equation(m, "cumul_down", domain=[t, t])
    cumul_down[same[i, j]] = cumul[j] <= cumul[i] + duration[j] + hard_max[i] * (1 - follows[i, j])

    # excess = min(duration, max(0, cumul - soft_max)), so that the excess of a run is not counted twice.
    partly = gp.Equation(m, "partly", domain=t)
    partly[t] = excess[t] >= cumul[t] - soft_max[t] - hard_max[t] * whole[t]
    entirely = gp.Equation(m, "entirely", domain=t)
    entirely[t] = excess[t] >= duration[t] * whole[t]

    model = gp.Model(
        m,
        "sequences",
        equations=[
            *(*degree, after, shortest, reset_length, reset_cumul),
            *(length_up, length_down, cumul_up, cumul_down, partly, entirely),
        ],
        problem="MIP",
        sense="min",
        objective=gp.Sum(t, penalty[t] * excess[t]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0, threads=4))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
