"""The first routing example: one vehicle, five locations on a line (simple_routing_program.py)."""

import _tsp


def solve():
    return {"objective": _tsp.solve([[abs(i - j) for j in range(5)] for i in range(5)])["objective"]}


if __name__ == "__main__":
    print(solve())
