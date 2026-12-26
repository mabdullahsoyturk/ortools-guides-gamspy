"""Each vehicle works in its own time window of two hours (vrp_time_windows_per_vehicles.py).

Upstream copies every location once per vehicle and allows one copy to be visited. Waiting is not allowed, so only
the time between the first and the last service of a vehicle matters, which is at most 120 minutes. The windows start at
540, 660, 780 and 900, the depot closes at 1020: the vehicle with the last window must be back within its 120 minutes.
The opening of the depot at 480 is no restriction because every customer is less than 60 minutes away. This gives a
model without vehicle index. A location can be left out for a penalty of 100000.
"""

import _data
import gamspy as gp
from _routing import Routing

VEHICLES, SERVICE, WINDOW, PENALTY = 4, 25, 120, 100000


def solve():
    time = [[t + (SERVICE if a else 0) for t in row] for a, row in enumerate(_data.TIME)]
    assert max(time[0]) <= 60
    r = Routing(time, vehicles=VEHICLES)
    c, i, j, arc, x = r.c, r.i, r.j, r.arc, r.x
    r.visit.lo[c] = 0

    since_first = r.matrix("since_first", [[0] * len(time), *time[1:]])
    elapsed = r.accumulate("elapsed", since_first, limit=WINDOW + max(row[0] for row in time))
    in_window = r.equation("in_window", [r.n, r.n])
    in_window[arc[i, c[j]]] = elapsed[i, j] <= WINDOW * x[i, j]

    last_window = gp.Variable(r.m, "last_window", type="binary", domain=r.n, description="last stop in the last window")
    someone = r.equation("someone")
    someone[...] = gp.Sum(c, last_window[c]) >= gp.Sum(c, x["0", c]) - (VEHICLES - 1)
    is_last = r.equation("is_last", r.n)
    is_last[c] = last_window[c] <= x[c, r.sink]
    closing = r.equation("closing", r.n)
    closing[c] = elapsed[c, r.sink] <= WINDOW * x[c, r.sink] + r.cost[c, r.sink] * (x[c, r.sink] - last_window[c])

    objective = r.minimize(r.travel_cost + PENALTY * gp.Sum(c, 1 - r.visit[c]))
    return {"objective": objective, "visited": round(r.visit.toDense().sum())}


if __name__ == "__main__":
    print(solve())
