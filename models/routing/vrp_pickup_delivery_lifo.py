"""Pickup and delivery where the goods loaded last are delivered first (vrp_pickup_delivery_lifo.py)."""

import _pickup


def solve():
    return _pickup.solve(policy="lifo")


if __name__ == "__main__":
    print(solve())
