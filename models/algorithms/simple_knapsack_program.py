"""Knapsack where the value of an item equals its weight (simple_knapsack_program.py)."""

import _knapsack

WEIGHTS = [565, 406, 194, 130, 435, 367, 230, 315, 393, 125, 670, 892, 600, 293, 712, 147, 421, 255]


def solve():
    return _knapsack.solve(WEIGHTS, [WEIGHTS], [850])


if __name__ == "__main__":
    print(solve())
