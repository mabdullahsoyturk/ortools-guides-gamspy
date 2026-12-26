"""Assignment of 4 tasks to 5 workers (assignment_mip.py, assignment_mb.py, assignment_sat.py)."""

import _assignment

COSTS = [[90, 80, 75, 70], [35, 85, 55, 65], [125, 95, 90, 95], [45, 110, 95, 115], [50, 100, 90, 100]]


def solve():
    m, w, t, x, one_worker, cost = _assignment.build(COSTS)
    one_task = _assignment.at_most_one_task(m, w, t, x)
    return {"objective": _assignment.solve(m, [one_worker, one_task], cost), "assignment": _assignment.pairs(x)}


if __name__ == "__main__":
    print(solve())
