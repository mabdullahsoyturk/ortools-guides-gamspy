"""Capacitated vehicle routing with time windows, minimizing the distance (cvrptw.py)."""

import _data
from _routing import Routing

DEMANDS = [0, 1, 1, 2, 4, 2, 4, 8, 8, 1, 2, 1, 2, 4, 4, 8, 8]
EARLIEST = [0, 7, 10, 16, 10, 0, 5, 0, 5, 0, 10, 10, 0, 5, 7, 10, 11]
LATEST = [30, 12, 15, 18, 13, 5, 10, 4, 10, 3, 16, 15, 5, 10, 8, 15, 15]


def solve():
    r = Routing(_data.DISTANCE, vehicles=4)
    r.load("load", r.vector("demand", DEMANDS), capacity=15)
    r.time_windows(r.matrix("travel_time", _data.TIME), r.vector("earliest", EARLIEST), r.vector("latest", LATEST))
    return {"objective": r.minimize(r.travel_cost), "routes": r.routes()}


if __name__ == "__main__":
    print(solve())
