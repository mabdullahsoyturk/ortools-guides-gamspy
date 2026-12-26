"""Vehicle routing with a different start node for each vehicle (vrp_starts_ends.py)."""

import _data
from _routing import Routing


def solve():
    r = Routing(_data.DISTANCE, vehicles=4, source=[1, 2, 15, 16])
    distance = r.accumulate("distance", r.cost, limit=2000)
    longest = r.longest(distance, r.cost)
    objective = r.minimize(r.travel_cost + 100 * longest)
    return {"objective": objective, "longest_route": round(longest.toValue())}


if __name__ == "__main__":
    print(solve())
