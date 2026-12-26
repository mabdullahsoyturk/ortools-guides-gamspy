"""Prove the optimum of a two-dimensional knapsack with rotation.

A knapsack problem over the areas gives an upper bound. If its items can be packed, they are an optimal solution.
"""

from ortools.sat.python import cp_model


def solver():
    out = cp_model.CpSolver()
    out.parameters.num_workers = 4
    return out


def packable(items, counts, width, height):
    """Decide if all items fit into the bin."""
    model = cp_model.CpModel()
    x_intervals, y_intervals, wide, high = [], [], [], []
    for (w, h, _, _), count in zip(items, counts):
        previous = None
        for _ in range(count):
            turned = model.new_bool_var("")
            a, b = w + (h - w) * turned, h + (w - h) * turned
            x, y = model.new_int_var(0, width, ""), model.new_int_var(0, height, "")
            right, top = model.new_int_var(0, width, ""), model.new_int_var(0, height, "")
            x_intervals.append(model.new_interval_var(x, a, right, ""))
            y_intervals.append(model.new_interval_var(y, b, top, ""))
            wide.append(a)
            high.append(b)
            if previous is not None:  # equal items in one order
                model.add(previous <= x * (height + 1) + y)
            previous = x * (height + 1) + y
    model.add_no_overlap_2d(x_intervals, y_intervals)
    model.add_cumulative(x_intervals, high, height)
    model.add_cumulative(y_intervals, wide, width)
    checker = solver()
    return checker.solve(model) == cp_model.OPTIMAL


def solve(items, width, height, scale=1000):
    """`items` has rows (width, height, copies, value). Returns the optimal value."""
    model = cp_model.CpModel()
    taken = [model.new_int_var(0, copies, "") for _, _, copies, _ in items]
    model.add(sum(w * h * count for (w, h, _, _), count in zip(items, taken)) <= width * height)
    model.maximize(sum(round(value * scale) * count for (_, _, _, value), count in zip(items, taken)))
    bound = solver()
    assert bound.solve(model) == cp_model.OPTIMAL
    assert packable(items, [bound.value(count) for count in taken], width, height), "the area bound is not attained"
    return bound.objective_value / scale
