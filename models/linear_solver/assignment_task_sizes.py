"""Assignment with a limit on the task size per worker (assignment_task_sizes_mip.py, assignment_task_sizes_sat.py)."""

import _assignment
import gamspy as gp

COSTS = [
    [90, 76, 75, 70, 50, 74, 12, 68],
    [35, 85, 55, 65, 48, 101, 70, 83],
    [125, 95, 90, 105, 59, 120, 36, 73],
    [45, 110, 95, 115, 104, 83, 37, 71],
    [60, 105, 80, 75, 59, 62, 93, 88],
    [45, 65, 110, 95, 47, 31, 81, 34],
    [38, 51, 107, 41, 69, 99, 115, 48],
    [47, 85, 57, 71, 92, 77, 109, 36],
    [39, 63, 97, 49, 118, 56, 92, 61],
    [47, 101, 71, 60, 88, 109, 52, 90],
]
TASK_SIZES = [10, 7, 3, 12, 15, 4, 11, 5]
TOTAL_SIZE_MAX = 15


def solve():
    m, w, t, x, one_worker, cost = _assignment.build(COSTS)
    size = gp.Parameter(m, "size", domain=t, records=list(enumerate(TASK_SIZES)))
    capacity = gp.Equation(m, "capacity", domain=w, description="limit on the total size of the tasks of a worker")
    capacity[w] = gp.Sum(t, size[t] * x[w, t]) <= TOTAL_SIZE_MAX
    return {"objective": _assignment.solve(m, [one_worker, capacity], cost), "assignment": _assignment.pairs(x)}


if __name__ == "__main__":
    print(solve())
