"""Pay for the largest node value on each route (vrp_node_max.py).

Upstream carries the running maximum of the node values along the route. Here the maximum is a flow on the arcs that
does not decrease, and the flow on the arcs to the depot is paid for. The bound of this model is weak, so a valid
inequality is added: the shortest tour through the customers with the largest value is too long for one vehicle, hence
at least two routes pay the largest value and every other route pays at least the smallest one.
"""

import _data
import _tsp
import gamspy as gp
from _routing import Routing

VALUES = [0, 42, 42, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 42, 42]
MAX_VALUE, MIN_VALUE = 42, 8
LIMIT = 3000


def solve():
    r = Routing(_data.DISTANCE, vehicles=4)
    distance = r.accumulate("distance", r.cost, limit=LIMIT)
    r.shorten(distance, r.cost, limit=LIMIT)
    longest = r.longest(distance, r.cost)
    i, j, c, arc, x = r.i, r.j, r.c, r.arc, r.x
    value = r.vector("value", VALUES)
    peak = gp.Variable(r.m, "peak", type="positive", domain=[r.n, r.n], description="largest value up to node i")
    at_least = r.equation("at_least", [r.n, r.n])
    at_least[arc[i, j]] = peak[i, j] >= value[i] * x[i, j]
    at_most = r.equation("at_most", [r.n, r.n])
    at_most[arc[i, j]] = peak[i, j] <= MAX_VALUE * x[i, j]
    carry = r.equation("carry", r.n)
    carry[c] = gp.Sum(arc[c, j], peak[c, j]) >= gp.Sum(arc[i, c], peak[i, c])
    dearest = [0] + [k for k, v in enumerate(VALUES) if v == MAX_VALUE]
    shortest_tour = _tsp.solve([[_data.DISTANCE[a][b] for b in dearest] for a in dearest])["objective"]
    assert shortest_tour > LIMIT
    paid = r.equation("paid")
    more_routes = gp.Sum(c, x["0", c]) - 2
    paid[...] = gp.Sum(c, peak[c, r.sink]) >= 2 * MAX_VALUE + MIN_VALUE * more_routes

    objective = r.minimize(r.travel_cost + 10 * longest + 4200 * gp.Sum(c, peak[c, r.sink]))
    return {"objective": objective, "longest_route": round(longest.toValue())}


if __name__ == "__main__":
    print(solve())
