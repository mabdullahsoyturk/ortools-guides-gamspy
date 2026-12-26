"""Customers 1 to 5 may only be visited after the vehicle has spent all its tokens (vrp_tokens.py).

Customers 6 to 18 take one token each. A vehicle starts with up to 20 tokens, so the condition says that no customer
that takes a token follows a customer that takes none.
"""

import gamspy as gp
from _routing import Routing

FREE = range(1, 6)
TAKES_TOKEN = range(6, 19)


def solve():
    backward = [(i, j) for i in FREE for j in TAKES_TOKEN]
    r = Routing([[10] * 19 for _ in range(19)], vehicles=4, forbidden=backward)
    distance = r.accumulate("distance", r.cost, limit=200)
    longest = r.longest(distance, r.cost)
    stops = gp.Variable(r.m, "stops", type="integer", description="arcs of the longest route")
    r.equation("round_up")[...] = 10 * stops >= longest
    objective = r.minimize(r.travel_cost + 100 * 10 * stops)
    return {"objective": objective, "longest_route": 10 * round(stops.toValue())}


if __name__ == "__main__":
    print(solve())
