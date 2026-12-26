"""Step function defined piecewise on integer intervals (step_function_sample_sat.py).

The function is 0 on 5-6 and 8-10, 2 on 0-1, 3-4 and 11-20, 3 at 7 and undefined at 2.
All solutions are enumerated as [x, value].
"""

import _pool
import gamspy as gp

INTERVALS = {"a": (0, 1, 2), "b": (3, 4, 2), "c": (5, 6, 0), "d": (7, 7, 3), "e": (8, 10, 0), "f": (11, 20, 2)}


def solve():
    m = gp.Container()
    s = gp.Set(m, "s", records=list(INTERVALS), description="intervals")
    first = gp.Parameter(m, "first", domain=s, records=[(k, lo) for k, (lo, _, _) in INTERVALS.items()])
    last = gp.Parameter(m, "last", domain=s, records=[(k, hi) for k, (_, hi, _) in INTERVALS.items()])
    height = gp.Parameter(m, "height", domain=s, records=[(k, h) for k, (_, _, h) in INTERVALS.items()])
    x = gp.Variable(m, "x", type="integer")
    x.up = 20
    value = gp.Variable(m, "value", type="positive")
    inside = gp.Variable(m, "inside", type="binary", domain=s, description="x lies in interval s")

    one_interval = gp.Equation(m, "one_interval")
    one_interval[...] = gp.Sum(s, inside[s]) == 1
    lower = gp.Equation(m, "lower")
    lower[...] = x >= gp.Sum(s, first[s] * inside[s])
    upper = gp.Equation(m, "upper")
    upper[...] = x <= gp.Sum(s, last[s] * inside[s])
    define_value = gp.Equation(m, "define_value")
    define_value[...] = value == gp.Sum(s, height[s] * inside[s])

    model = gp.Model(
        m, "step", equations=[one_interval, lower, upper, define_value], problem="MIP", sense="feasibility"
    )
    return {"solutions": sorted(list(s) for s in _pool.enumerate_solutions(model, x, value))}


if __name__ == "__main__":
    print(solve())
