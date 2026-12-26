"""Nurse schedule for three days: the first five feasible solutions (nurses_sat.py).

Which five schedules are found depends on the solver. The number of shifts per nurse, sorted, is always the same.
"""

import _nurses
import _pool
import gamspy as gp

SOLUTION_LIMIT = 5


def solve():
    m, _, _, _, works, equations = _nurses.build(num_nurses=4, num_days=3, num_shifts=3)
    model = gp.Model(m, "nurses", equations=equations, problem="MIP", sense="feasibility")
    schedules = [s for (s,) in _pool.enumerate_solutions(model, works, limit=SOLUTION_LIMIT)]
    counts = [sorted(sum(nurse == str(k) for nurse, _, _ in s) for k in range(4)) for s in schedules]
    return {"n_solutions": len(schedules), "shifts_per_nurse": counts}


if __name__ == "__main__":
    print(solve())
