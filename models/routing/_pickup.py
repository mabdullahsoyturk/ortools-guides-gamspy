"""Pickup and delivery routing with a global span cost, shared by the three policies.

before[a, b] says that a is visited before b by the same vehicle. An arc (i, j) puts j directly behind i, so every other
customer is before i exactly if it is before j. A request is served by one vehicle in the right order if its pickup is
before its delivery. The full instance (8 requests, 4 vehicles) does not close within minutes, so the default holds only
the requests between the first 10 customers.
"""

import _data
import gamspy as gp
from _routing import Routing

REQUESTS = [(1, 6), (2, 10), (4, 3), (5, 9), (7, 8), (15, 11), (13, 12), (16, 14)]


def solve(policy=None, customers=10, vehicles=3):
    size = customers + 1
    requests = [pair for pair in REQUESTS if max(pair) < size]
    r = Routing([row[:size] for row in _data.DISTANCE[:size]], vehicles)
    distance = r.accumulate("distance", r.cost, limit=3000)
    longest = r.longest(distance, r.cost)
    m, i, j, c, n, x = r.m, r.i, r.j, r.c, r.n, r.x
    k = gp.Alias(m, "k", n)
    before = gp.Variable(m, "before", type="binary", domain=[n, n])
    both = gp.Set(m, "both", domain=[n, n], description="pairs of customers")
    both[i, j] = c[i] & c[j] & ~i.sameAs(j)

    direct = r.equation("direct", [n, n])
    direct[both[i, j]] = before[i, j] >= x[i, j]
    one_order = r.equation("one_order", [n, n])
    one_order[both[i, j]].where[gp.Ord(i) < gp.Ord(j)] = before[i, j] + before[j, i] <= 1
    first = r.equation("first", [n, n])
    first[both[i, j]] = before[i, j] <= 1 - x["0", j]
    last = r.equation("last", [n, n])
    last[both[i, j]] = before[i, j] <= 1 - x[i, r.sink]
    triple = gp.Set(m, "triple", domain=[n, n, n])
    triple[i, j, k] = both[i, j] & both[j, k] & both[i, k]
    inherit = r.equation("inherit", [n, n, n])
    inherit[triple[i, j, k]] = before[k, j] >= before[k, i] - (1 - x[i, j] - x[j, i])
    only_inherit = r.equation("only_inherit", [n, n, n])
    only_inherit[triple[i, j, k]] = before[k, j] <= before[k, i] + 1 - x[i, j]
    for pickup, delivery in requests:
        before.lo[str(pickup), str(delivery)] = 1

    if policy:
        p, d, p2, d2 = (gp.Alias(m, name, n) for name in ("p", "d", "p2", "d2"))
        two = gp.Set(
            m,
            "two",
            domain=[n, n, n, n],
            records=[(*a, *b) for a in requests for b in requests if a != b],
            description="two requests",
        )
        order = r.equation("order", [n, n, n, n])
        if policy == "fifo":  # not picked up first and delivered last
            order[two[p, d, p2, d2]] = before[p, p2] + before[d2, d] <= 1
        else:  # lifo: not p, p2, d, d2
            order[two[p, d, p2, d2]] = before[p, p2] + before[p2, d] + before[d, d2] <= 2

    objective = r.minimize(r.travel_cost + 100 * longest)
    return {"objective": objective, "longest_route": round(longest.toValue())}
