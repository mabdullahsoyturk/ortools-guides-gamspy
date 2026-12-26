"""Vehicle routing with time windows, minimizing the travel time (vrp_time_windows.py, vrptw_store_solution_data.py)."""

import _data
from _routing import Routing

EARLIEST = [0, 7, 10, 16, 10, 0, 5, 0, 5, 0, 10, 10, 0, 5, 7, 10, 11]
LATEST = [5, 12, 15, 18, 13, 5, 10, 4, 10, 3, 16, 15, 5, 10, 8, 15, 15]


def solve():
    r = Routing(_data.TIME, vehicles=4)
    r.time_windows(r.cost, r.vector("earliest", EARLIEST), r.vector("latest", LATEST))
    return {"objective": r.minimize(r.travel_cost), "routes": r.routes()}


if __name__ == "__main__":
    print(solve())
