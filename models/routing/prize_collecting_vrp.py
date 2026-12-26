"""Vehicle routing with limited route length and a prize for each visited city (prize_collecting_vrp_sat.py).

Every vehicle must make a trip, as in the CP-SAT sample. The routing sample (prize_collecting_vrp.py) adds the longest
route to the cost and allows unused vehicles. The full instance (40 cities, 4 vehicles) is not proven optimal by the
sample, so the default holds the first cities only.
"""

import _data
import gamspy as gp
from _routing import Routing

MAX_DISTANCE = 80000
PRIZES = [60000, 50000, 40000, 30000]


def solve(cities=16, vehicles=2):
    distance = [row[:cities] for row in _data.city_distances()[:cities]]
    r = Routing(distance, vehicles)
    c = r.c
    r.visit.lo[c] = 0
    prize = r.vector("prize", [0] + [PRIZES[k % 4] for k in range(1, cities)])
    driven = r.accumulate("driven", r.cost, limit=MAX_DISTANCE)
    r.shorten(driven, r.cost, limit=MAX_DISTANCE)
    all_drive = r.equation("all_drive")
    all_drive[...] = gp.Sum(c, r.x["0", c]) == vehicles
    objective = r.minimize(r.travel_cost - gp.Sum(c, prize[c] * r.visit[c]))
    return {"objective": -objective, "n_visited": round(r.visit.toDense().sum())}


if __name__ == "__main__":
    print(solve())
