"""Minimum cost flow, figure 8.1 of Bradley, Hax and Magnanti (simple_min_cost_flow_program.py)."""

import _flow

TAILS = [0, 0, 1, 1, 1, 2, 2, 3, 4]
HEADS = [1, 2, 2, 3, 4, 3, 4, 4, 2]
CAPACITIES = [15, 8, 20, 4, 10, 15, 4, 20, 5]
COSTS = [4, 4, 2, 2, 6, 1, 3, 2, 3]
SUPPLIES = {0: 20, 1: 0, 2: 0, 3: -5, 4: -15}


def solve():
    objective, flow = _flow.min_cost_flow(list(zip(TAILS, HEADS, CAPACITIES, COSTS)), SUPPLIES)
    return {"objective": objective, "flow": {f"{t}-{h}": level for (t, h), level in flow.items()}}


if __name__ == "__main__":
    print(solve())
