"""Vehicle routing that also minimizes the longest route (vrp_global_span.py, vrp_initial_routes.py,
vrp_solution_callback.py).

The three samples share this model; the other two add a start solution and a callback.
"""

import _data
from _routing import Routing


def solve():
    r = Routing(_data.DISTANCE, vehicles=4)
    distance = r.accumulate("distance", r.cost, limit=3000)
    longest = r.longest(distance, r.cost)
    objective = r.minimize(r.travel_cost + 100 * longest)
    return {"objective": objective, "longest_route": round(longest.toValue())}


if __name__ == "__main__":
    print(solve())
