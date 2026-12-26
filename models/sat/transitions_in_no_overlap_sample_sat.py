"""Sequence-dependent delays and transition penalties on one machine (transitions_in_no_overlap_sample_sat.py)."""

import _circuit
import gamspy as gp

HORIZON, NUM_TASKS, DURATION = 40, 4, 5
PENALTIES = [(1, 0, 10), (2, 0, 10), (3, 0, 10), (2, 1, 10), (3, 1, 10), (3, 2, 10)]
DELAYS = [(1, 0, 10), (0, 1, 10), (3, 0, 10), (0, 3, 10), (1, 2, 10), (2, 1, 10), (3, 2, 10), (2, 3, 10)]


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(NUM_TASKS), description="tasks")
    duration = gp.Parameter(m, "duration", domain=t, records=[(k, DURATION) for k in range(NUM_TASKS)])
    penalty = gp.Parameter(m, "penalty", domain=[t, t], records=PENALTIES)
    delay = gp.Parameter(m, "delay", domain=[t, t], records=DELAYS)
    start = gp.Variable(m, "start", type="positive", domain=t)
    start.up[t] = HORIZON

    i, j, first, _, follows, degree = _circuit.build(m, t)
    after = _circuit.start_after(m, i, j, follows, start, duration, HORIZON, delay)
    first_starts = gp.Equation(m, "first_starts", domain=t, description="the first task starts at 0")
    first_starts[t] = start[t] <= HORIZON * (1 - first[t])

    model = gp.Model(
        m,
        "transitions",
        equations=[*degree, after, first_starts],
        problem="MIP",
        sense="min",
        objective=gp.Sum([i, j], penalty[i, j] * follows[i, j]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    level = start.toDense()
    return {"objective": model.objective_value, "sequence": sorted(range(NUM_TASKS), key=lambda k: level[k])}


if __name__ == "__main__":
    print(solve())
