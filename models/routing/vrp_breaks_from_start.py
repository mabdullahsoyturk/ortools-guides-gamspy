"""Breaks relative to the start of each route, with a fixed start time per vehicle (vrp_breaks_from_start.py).

Vehicle v starts at minute 15 v. A break of 5 minutes starts 25 to 45 minutes after that. The service time of 15 minutes
is not part of the time between two stops upstream: it only cannot overlap with a break, while two services of a vehicle
may overlap. A vehicle may wait at most 10 minutes between two stops, so there is no break on an arc that
would need more. The full instance (16 customers, 4 vehicles) does not close within minutes, so the default is a
smaller one.
Times are measured from the start of the route; the vehicle only matters for the global span.
"""

import _data
import gamspy as gp
from _routing import BreakRouting

SERVICE = [0] + [15] * 16
FIRST_BREAK, LAST_BREAK, LENGTH = 25, 45, 5
MAX_WAIT, LIMIT = 10, 180
FIRST_START = 15


def solve(customers=8, vehicles=2):
    size = customers + 1
    r = BreakRouting([row[:size] for row in _data.BREAK_TIME[:size]], vehicles)
    service = r.vector("service", SERVICE[:size])
    r.drive(r.cost, service, LENGTH, max_wait=MAX_WAIT)
    m, c, i, j, arc, x = r.m, r.c, r.i, r.j, r.arc, r.x

    before = r.equation("before", [r.n, r.n])
    before[arc[i, j]] = (
        r.t[i, j] + service[i] * x[i, j] <= LAST_BREAK * (x[i, j] - r.paused[i, j]) + LIMIT * r.paused[i, j]
    )
    after = r.equation("after", [r.n, r.n])
    after[arc[i, j]] = r.t[i, j] + r.cost[i, j] * x[i, j] + r.wait[i, j] >= (FIRST_BREAK + LENGTH) * r.pause[i, j]
    at_depot = r.equation("at_depot", r.n)
    taken = r.paused[c, r.sink] + r.pause[c, r.sink]
    at_depot[c] = r.end_time(r.cost, c) <= LAST_BREAK * (x[c, r.sink] - taken) + LIMIT * taken

    v = gp.Set(m, "v", records=range(1, vehicles + 1), description="vehicles")
    start = gp.Parameter(m, "start", domain=v, records=[(k, FIRST_START * k) for k in range(1, vehicles + 1)])
    leaves = gp.Variable(m, "leaves", type="binary", domain=[v, r.n], description="v serves customer c first")
    departure = gp.Variable(m, "departure", type="positive", domain=[r.n, r.n], description="start time of the route")
    one_first = r.equation("one_first", v)
    one_first[v] = gp.Sum(c, leaves[v, c]) <= 1
    first = r.equation("first", r.n)
    first[c] = gp.Sum(v, leaves[v, c]) == x["0", c]
    first_departure = r.equation("first_departure", r.n)
    first_departure[c] = departure["0", c] == gp.Sum(v, start[v] * leaves[v, c])
    keep = r.equation("keep", r.n)
    keep[c] = gp.Sum(arc[i, c], departure[i, c]) == gp.Sum(arc[c, j], departure[c, j])
    latest = FIRST_START * vehicles
    only_used = r.equation("departure_used", [r.n, r.n])
    only_used[arc[i, j]] = departure[i, j] <= latest * x[i, j]
    at_least = r.equation("departure_least", [r.n, r.n])
    at_least[arc[i, j]] = departure[i, j] >= FIRST_START * x[i, j]

    last_end = gp.Variable(m, "last_end", type="positive")
    first_start = gp.Variable(m, "first_start", type="positive")
    first_start.up = latest
    ends = r.equation("ends", r.n)
    ends[c] = last_end >= gp.Sum(arc[c, j], departure[c, j] + r.t[c, j] + r.cost[c, r.sink] * x[c, j])
    ends_exact = r.equation("ends_exact", r.n)
    ends_exact[c] = last_end >= departure[c, r.sink] + r.end_time(r.cost, c)
    within = r.equation("within", r.n)
    within[c] = departure[c, r.sink] + r.end_time(r.cost, c) <= LIMIT
    starts = r.equation("starts", v)
    starts[v] = first_start <= start[v] + latest * (1 - gp.Sum(c, leaves[v, c]))
    # Valid: the vehicles together drive at most from their start times to the last end.
    together = r.equation("together")
    together[...] = gp.Sum(v, last_end - start[v]) >= gp.Sum(c, r.end_time(r.cost, c))
    objective = r.minimize(r.travel_cost + 10 * (last_end - first_start))
    return {"objective": objective, "span": round(last_end.toValue() - first_start.toValue())}


if __name__ == "__main__":
    print(solve())
