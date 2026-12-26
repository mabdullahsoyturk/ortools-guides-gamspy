"""Pickup and delivery: both stops of a request are on one route, in order (vrp_pickup_delivery.py)."""

import _pickup


def solve():
    return _pickup.solve()


if __name__ == "__main__":
    print(solve())
