"""Detect whether two intervals overlap (overlapping_intervals_sample_sat.py).

Interval a has length 3, interval b length 2, both within 0..7.
All solutions [start_a, start_b, overlap] are enumerated.
"""

import _pool
import gamspy as gp

HORIZON, DURATION_A, DURATION_B = 7, 3, 2


def solve():
    m = gp.Container()
    start_a = gp.Variable(m, "start_a", type="integer")
    start_b = gp.Variable(m, "start_b", type="integer")
    start_a.up = HORIZON - DURATION_A
    start_b.up = HORIZON - DURATION_B
    a_after_b = gp.Variable(m, "a_after_b", type="binary")
    b_after_a = gp.Variable(m, "b_after_a", type="binary")
    overlap = gp.Variable(m, "overlap", type="binary")

    if_a_after_b = gp.Equation(m, "if_a_after_b")
    if_a_after_b[...] = start_a >= start_b + DURATION_B - HORIZON * (1 - a_after_b)
    if_not_a_after_b = gp.Equation(m, "if_not_a_after_b")
    if_not_a_after_b[...] = start_a <= start_b + DURATION_B - 1 + HORIZON * a_after_b
    if_b_after_a = gp.Equation(m, "if_b_after_a")
    if_b_after_a[...] = start_b >= start_a + DURATION_A - HORIZON * (1 - b_after_a)
    if_not_b_after_a = gp.Equation(m, "if_not_b_after_a")
    if_not_b_after_a[...] = start_b <= start_a + DURATION_A - 1 + HORIZON * b_after_a
    one_case = gp.Equation(m, "one_case")
    one_case[...] = a_after_b + b_after_a + overlap == 1

    model = gp.Model(
        m,
        "overlap_model",
        equations=[if_a_after_b, if_not_a_after_b, if_b_after_a, if_not_b_after_a, one_case],
        problem="MIP",
        sense="feasibility",
    )
    return {"solutions": sorted(list(s) for s in _pool.enumerate_solutions(model, start_a, start_b, overlap))}


if __name__ == "__main__":
    print(solve())
