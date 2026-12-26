"""Assign 50 tasks to as few time slots as possible, at most three tasks per slot (task_allocation_sat.py)."""

import gamspy as gp

AVAILABLE = [  # first slot and number of consecutive slots in which the task can be done
    *((8, 8), (42, 8), (27, 8), (15, 5), (14, 3), (11, 3), (17, 8), (42, 7), (3, 3), (25, 9)),
    *((49, 1), (28, 4), (49, 1), (38, 9), (6, 4), (31, 3), (7, 7), (12, 7), (33, 6), (21, 5)),
    *((17, 4), (17, 4), (6, 4), (7, 10), (29, 6), (41, 9), (11, 5), (33, 4), (38, 8), (15, 3)),
    *((5, 4), (25, 3), (8, 5), (43, 6), (13, 4), (14, 4), (29, 5), (36, 5), (31, 5), (23, 10)),
    *((20, 10), (5, 5), (15, 5), (2, 9), (16, 6), (9, 10), (32, 3), (28, 8), (38, 3), (14, 7)),
]
SLOTS, CAPACITY = 50, 3


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(len(AVAILABLE)), description="tasks")
    s = gp.Set(m, "s", records=range(SLOTS), description="slots")
    pairs = [(k, slot) for k, (first, count) in enumerate(AVAILABLE) for slot in range(first, first + count)]
    can = gp.Set(m, "can", domain=[t, s], records=pairs)
    x = gp.Variable(m, "x", type="binary", domain=[t, s])
    used = gp.Variable(m, "used", type="binary", domain=s)
    once = gp.Equation(m, "once", domain=t)
    once[t] = gp.Sum(can[t, s], x[t, s]) == 1
    capacity = gp.Equation(m, "capacity", domain=s)
    capacity[s] = gp.Sum(can[t, s], x[t, s]) <= CAPACITY * used[s]
    link = gp.Equation(m, "link", domain=[t, s])
    link[can[t, s]] = x[t, s] <= used[s]
    model = gp.Model(
        m, "slots", equations=[once, capacity, link], problem="MIP", sense="min", objective=gp.Sum(s, used[s])
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
