"""The job shop instance ft06 with six jobs and six machines (jobshop_ft06_sat.py)."""

import _jobshop


def solve():
    return _jobshop.solve(lambda a, b: 0, horizon=sum(map(sum, _jobshop.DURATIONS)))


if __name__ == "__main__":
    print(solve())
