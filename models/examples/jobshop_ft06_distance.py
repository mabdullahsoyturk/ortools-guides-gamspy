"""Job shop ft06 with a minimum time between consecutive jobs on a machine (jobshop_ft06_distance_sat.py).

The time between jobs a and b is |a - b|. Upstream applies it to consecutive jobs with circuit constraints. Because of
the triangle inequality it can be applied to all pairs of jobs on a machine instead.
"""

import _jobshop


def solve():
    return _jobshop.solve(lambda a, b: abs(a - b), horizon=150)


if __name__ == "__main__":
    print(solve())
