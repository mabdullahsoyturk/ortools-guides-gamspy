"""Task that takes one hour longer if it spans the lunch break (scheduling_with_calendar_sample_sat.py).

All solutions are enumerated as [start, duration, across].
"""

import _pool
import gamspy as gp

NOT_ACROSS = [8, 9, 10, 14, 15]
ACROSS = [11, 12]


def solve():
    m = gp.Container()
    h = gp.Set(m, "h", records=NOT_ACROSS + ACROSS, description="possible start hours")
    spans = gp.Set(m, "spans", domain=h, records=ACROSS, description="start hours that span the break")
    hour = gp.Parameter(m, "hour", domain=h, records=[(k, k) for k in NOT_ACROSS + ACROSS])
    starts = gp.Variable(m, "starts", type="binary", domain=h)
    start = gp.Variable(m, "start", type="positive")
    duration = gp.Variable(m, "duration", type="positive")
    across = gp.Variable(m, "across", type="binary")

    one_start = gp.Equation(m, "one_start")
    one_start[...] = gp.Sum(h, starts[h]) == 1
    define_start = gp.Equation(m, "define_start")
    define_start[...] = start == gp.Sum(h, hour[h] * starts[h])
    define_across = gp.Equation(m, "define_across")
    define_across[...] = across == gp.Sum(spans[h], starts[h])
    define_duration = gp.Equation(m, "define_duration")
    define_duration[...] = duration == 3 + across
    end_of_day = gp.Equation(m, "end_of_day")
    end_of_day[...] = start + duration <= 18

    model = gp.Model(
        m,
        "calendar",
        equations=[one_start, define_start, define_across, define_duration, end_of_day],
        problem="MIP",
        sense="feasibility",
    )
    return {"solutions": sorted(list(s) for s in _pool.enumerate_solutions(model, start, duration, across))}


if __name__ == "__main__":
    print(solve())
