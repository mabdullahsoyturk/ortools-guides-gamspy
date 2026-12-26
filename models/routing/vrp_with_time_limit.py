"""Nineteen customers at distance 1 from each other, five vehicles (vrp_with_time_limit.py)."""

import gamspy as gp
from _routing import Routing


def solve():
    r = Routing([[1] * 20 for _ in range(20)], vehicles=5)
    distance = r.accumulate("distance", r.cost, limit=20)
    longest = r.longest(distance, r.cost)
    whole = gp.Variable(r.m, "whole", type="integer", description="the longest route is a whole number")
    r.equation("round_up")[...] = whole >= longest
    objective = r.minimize(r.travel_cost + 100 * whole)
    return {"objective": objective, "longest_route": round(whole.toValue())}


if __name__ == "__main__":
    print(solve())
