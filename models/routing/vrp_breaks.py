"""Vehicle routing where each vehicle takes a break of 10 minutes between minute 50 and 60 (vrp_breaks.py).

All vehicles start at time 0 and may wait at most 10 minutes between two stops. The cost is the driving and service time
plus 10 times the longest route. The full instance (16 customers, 4 vehicles) does not close within minutes, so the
default is a smaller one.
"""

import _data
import gamspy as gp
from _routing import BreakRouting

SERVICE = [0] + [15] * 16
FIRST_BREAK, LAST_BREAK, LENGTH = 50, 60, 10
MAX_WAIT, LIMIT = 10, 180


def solve(customers=8, vehicles=2):
    size = customers + 1
    amount = [[t + SERVICE[a] for t in row[:size]] for a, row in enumerate(_data.BREAK_TIME[:size])]
    r = BreakRouting(amount, vehicles)
    service = r.vector("service", SERVICE[:size])
    r.drive(r.cost, service, LENGTH, max_wait=MAX_WAIT)
    c, i, j, arc, x = r.c, r.i, r.j, r.arc, r.x

    # The break starts after the service at i and in its window, and it ends before the service at j.
    before = r.equation("before", [r.n, r.n])
    before[arc[i, j]] = (
        r.t[i, j] + service[i] * x[i, j] <= LAST_BREAK * (x[i, j] - r.paused[i, j]) + LIMIT * r.paused[i, j]
    )
    after = r.equation("after", [r.n, r.n])
    after[arc[i, j]] = r.t[i, j] + r.cost[i, j] * x[i, j] + r.wait[i, j] >= (FIRST_BREAK + LENGTH) * r.pause[i, j]
    # A vehicle that is back in time takes its break at the depot.
    at_depot = r.equation("at_depot", r.n)
    taken = r.paused[c, r.sink] + r.pause[c, r.sink]
    at_depot[c] = r.end_time(r.cost, c) <= LAST_BREAK * (x[c, r.sink] - taken) + LIMIT * taken

    longest = gp.Variable(r.m, "longest", type="positive")
    last = r.equation("last", r.n)
    last[c] = longest >= r.end_time(r.cost, c)
    # Valid: a route through c takes at least the time so far and the direct way back.
    bound = r.equation("bound", r.n)
    bound[c] = longest >= gp.Sum(arc[c, j], r.t[c, j] + r.cost[c, r.sink] * x[c, j])
    # Valid: the vehicles together drive at most `vehicles` times the longest route.
    together = r.equation("together")
    together[...] = r.vehicles * longest >= gp.Sum(c, r.end_time(r.cost, c))
    objective = r.minimize(r.travel_cost + 10 * longest)
    return {"objective": objective, "longest_route": round(longest.toValue())}


if __name__ == "__main__":
    print(solve())
