"""Vehicle routing with four vehicles and no other constraint (vrp.py).

Nothing makes it worthwhile to use a second vehicle, so the optimum is the travelling salesman tour. The distance flow
only excludes subtours.
"""

import _data
from _routing import Routing


def solve():
    r = Routing(_data.DISTANCE, vehicles=4)
    r.accumulate("distance", r.cost, limit=sum(max(row) for row in _data.DISTANCE))
    return {"objective": r.minimize(r.travel_cost), "routes": r.routes()}


if __name__ == "__main__":
    print(solve())
