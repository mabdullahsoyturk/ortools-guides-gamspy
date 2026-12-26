"""Capacitated vehicle routing with time windows and reloading at the depot (cvrp_reload.py).

Nodes 1 to 5 are optional visits to the depot where a vehicle takes new load. Upstream forbids trips between the depot
and these nodes with a distance of 10000, the length limit of a route. Those arcs are left out here. Customers can be
dropped for a penalty of 100000. The longest route is penalized with 100 per metre. The full instance
(16 customers, 3 vehicles) does not close within minutes, so the default is a smaller one.
"""

import _data
import gamspy as gp
from _routing import Routing

RELOADS = range(1, 6)
BLOCKS = [(4, 4)] * 6 + _data.LOCATIONS[1:]
DEMANDS = [0] + [15] * 5 + [3, 3, 3, 4, 3, 4, 8, 8, 3, 3, 3, 3, 4, 4, 8, 8]  # at a reload node: amount loaded
EARLIEST = [0, 0, 0, 0, 0, 0, 75, 75, 60, 45, 0, 50, 0, 10, 0, 75, 85, 5, 15, 10, 45, 30]
LATEST = [0] + [1000] * 5 + [850, 850, 700, 550, 800, 600, 1000, 200, 1000, 850, 950, 150, 250, 200, 550, 400]
CAPACITY, MAX_DISTANCE, MAX_TIME = 15, 10000, 1500
TIME_PER_UNIT, SPEED = 5, 5 * 60 / 3.6
PENALTY = 100000


def solve(customers=6, vehicles=2):
    nodes = range(1 + len(RELOADS) + customers)
    blocks = [BLOCKS[a] for a in nodes]
    distance = [[114 * abs(x1 - x2) + 80 * abs(y1 - y2) for x2, y2 in blocks] for x1, y1 in blocks]
    minutes = [[TIME_PER_UNIT * DEMANDS[a] + int(distance[a][b] / SPEED) for b in nodes] for a in nodes]
    same_place = [(a, b) for a in range(6) for b in range(6)]
    r = Routing(distance, vehicles, forbidden=same_place)
    c, i, j, arc, x = r.c, r.i, r.j, r.arc, r.x
    reload = gp.Set(r.m, "reload", domain=r.n, records=RELOADS, description="visits to the depot during a route")
    r.visit.lo[c] = 0
    ordered = r.equation("ordered", r.n)  # the reload nodes are identical, so they are used in order
    ordered[reload[i]].where[gp.Ord(i) > 2] = r.visit[i] <= r.visit[i.lag(1)]

    # Load collected since the depot or the last reload.
    demand = r.vector("demand", DEMANDS[: len(nodes)])
    load = gp.Variable(r.m, "load", type="positive", domain=[r.n, r.n])
    collect = r.equation("collect", r.n)
    collect[c].where[~reload[c]] = (
        gp.Sum(arc[c, j], load[c, j]) == gp.Sum(arc[i, c], load[i, c]) + demand[c] * r.visit[c]
    )
    empty = r.equation("empty", [r.n, r.n])
    empty[arc[i, j]].where[r.s[i] | reload[i]] = load[i, j] == 0
    capacity = r.equation("capacity", [r.n, r.n])
    capacity[arc[i, j]] = load[i, j] <= CAPACITY * x[i, j]

    time = r.matrix("time", minutes)
    t = r.time_windows(time, r.vector("earliest", EARLIEST[: len(nodes)]), r.vector("latest", LATEST[: len(nodes)]))
    back = r.equation("back", r.n)
    back[c] = t[c, r.sink] + time[c, r.sink] * x[c, r.sink] <= MAX_TIME
    length = r.accumulate("length", r.cost, limit=MAX_DISTANCE)
    longest = r.longest(length, r.cost)
    # Valid: every tour from and to the depot holds at most 15 units.
    tours = r.equation("tours")
    tours[...] = gp.Sum(arc["0", j], x["0", j]) + gp.Sum(reload, r.visit[reload]) >= (
        gp.Sum(c.where[~reload[c]], demand[c] * r.visit[c]) / CAPACITY
    )
    customers = gp.Sum(c.where[~reload[c]], 1 - r.visit[c])
    objective = r.minimize(r.travel_cost + 100 * longest + PENALTY * customers)
    return {"objective": objective, "longest_route": round(longest.toValue())}


if __name__ == "__main__":
    print(solve())
