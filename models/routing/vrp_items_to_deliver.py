"""Collect enough items from optional suppliers and deliver them (vrp_items_to_deliver.py).

Two vehicles drive from node 0 to node 1 and together deliver at least 11 items x and 13 items y.
"""

import _data
import gamspy as gp
from _routing import Routing

ITEMS_X = [0, 0, 2, 2, 4, 4, 4, 5, 1, 2, 2, 0, 0, 0, 0, 0, 0]
ITEMS_Y = [0, 0, 0, 0, 0, 0, 0, 0, 3, 2, 1, 3, 3, 3, 3, 3, 5]
REQUIRED_X, REQUIRED_Y = 11, 13


def solve():
    r = Routing(_data.DISTANCE, vehicles=2, source=0, sink=1)
    r.visit.lo[r.c] = 0
    distance = r.accumulate("distance", r.cost, limit=2000)
    longest = r.longest(distance, r.cost)
    for name, items, required in (("x", ITEMS_X, REQUIRED_X), ("y", ITEMS_Y, REQUIRED_Y)):
        supply = r.vector(f"supply_{name}", items)
        r.load(f"load_{name}", supply, capacity=15)
        r.equation(f"required_{name}")[...] = gp.Sum(r.c, supply[r.c] * r.visit[r.c]) >= required
    objective = r.minimize(r.travel_cost + 100 * longest)
    return {"objective": objective, "longest_route": round(longest.toValue())}


if __name__ == "__main__":
    print(solve())
