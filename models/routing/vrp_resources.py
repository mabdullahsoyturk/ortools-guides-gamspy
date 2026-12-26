"""Vehicle routing with time windows and two loading docks at the depot (vrp_resources.py).

Loading and unloading a vehicle each occupy one of the two docks for 5 minutes, also for vehicles that are not used. All
four vehicles must start loading before minute 5, so two start at 0 and two at 5, and unloading begins at 10 or later.
Unloading is modelled on whole minutes, which is exact because all times are integers.
"""

import _data
import gamspy as gp
from _routing import Routing

EARLIEST = [0, 7, 10, 5, 5, 0, 5, 0, 5, 0, 10, 10, 0, 5, 7, 10, 5]
LATEST = [5, 12, 15, 14, 13, 5, 10, 10, 10, 5, 16, 15, 5, 10, 12, 15, 15]
DOCKS, DOCK_TIME, HORIZON = 2, 5, 60


def solve():
    r = Routing(_data.TIME, vehicles=4)
    t = r.time_windows(r.cost, r.vector("earliest", EARLIEST), r.vector("latest", LATEST))
    m, c, x = r.m, r.c, r.x
    early = gp.Variable(m, "early", type="binary", domain=r.n, description="route to first customer c starts at 0")
    late_start = r.equation("late_start", r.n)
    late_start[c] = t["0", c] >= DOCK_TIME * (x["0", c] - early[c])
    first_shift = r.equation("first_shift")
    first_shift[...] = gp.Sum(c, early[c]) <= DOCKS

    k = gp.Set(m, "k", records=range(2 * DOCK_TIME, HORIZON + 1), description="minutes when unloading can start")
    begin = gp.Alias(m, "begin", k)
    unload = gp.Variable(m, "unload", type="binary", domain=[r.n, k], description="last customer c, unloading at k")
    unloads = r.equation("unloads", r.n)
    unloads[c] = gp.Sum(k, unload[c, k]) == x[c, r.sink]
    after_route = r.equation("after_route", r.n)
    after_route[c] = gp.Sum(k, k.val * unload[c, k]) >= t[c, r.sink] + r.cost[c, r.sink] * x[c, r.sink]
    docks = r.equation("docks", k)
    docks[k] = (
        gp.Sum(gp.Domain(c, begin).where[(begin.val <= k.val) & (begin.val > k.val - DOCK_TIME)], unload[c, begin])
        <= DOCKS
    )
    return {"objective": r.minimize(r.travel_cost), "routes": r.routes()}


if __name__ == "__main__":
    print(solve())
