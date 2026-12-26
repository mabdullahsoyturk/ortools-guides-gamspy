"""Capacitated vehicle routing (vrp_capacity.py)."""

import _data
from _routing import Routing

DEMANDS = [0, 1, 1, 2, 4, 2, 4, 8, 8, 1, 2, 1, 2, 4, 4, 8, 8]


def solve():
    r = Routing(_data.DISTANCE, vehicles=4)
    r.load("load", r.vector("demand", DEMANDS), capacity=15)
    return {"objective": r.minimize(r.travel_cost), "routes": r.routes()}


if __name__ == "__main__":
    print(solve())
