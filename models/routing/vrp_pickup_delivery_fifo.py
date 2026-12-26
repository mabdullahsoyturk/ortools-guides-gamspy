"""Pickup and delivery where goods are delivered in the order of their pickup (vrp_pickup_delivery_fifo.py)."""

import _pickup


def solve():
    return _pickup.solve(policy="fifo")


if __name__ == "__main__":
    print(solve())
