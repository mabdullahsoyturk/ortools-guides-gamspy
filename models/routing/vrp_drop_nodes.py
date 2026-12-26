"""Capacitated vehicle routing where customers can be dropped for a penalty (vrp_drop_nodes.py)."""

import _data
import gamspy as gp
from _routing import Routing

DEMANDS = [0, 1, 1, 3, 6, 3, 6, 8, 8, 1, 2, 1, 2, 6, 6, 8, 8]
PENALTY = 1000


def solve():
    r = Routing(_data.DISTANCE, vehicles=4)
    r.visit.lo[r.c] = 0
    r.load("load", r.vector("demand", DEMANDS), capacity=15)
    objective = r.minimize(r.travel_cost + PENALTY * gp.Sum(r.c, 1 - r.visit[r.c]))
    return {"objective": objective, "routes": r.routes()}


if __name__ == "__main__":
    print(solve())
