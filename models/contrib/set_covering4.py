"""Cheapest alternatives that contain every object exactly once, or at least once (set_covering4.py)."""

from _d_covering import solve_covering

# alternative: (cost, objects)
ALTERNATIVES = {
    1: (19, [1, 6]),
    2: (16, [2, 6, 8]),
    3: (18, [1, 4, 7]),
    4: (13, [2, 3, 5]),
    5: (15, [2, 5]),
    6: (19, [2, 3]),
    7: (15, [2, 3, 4]),
    8: (17, [4, 5, 8]),
    9: (16, [3, 6, 8]),
    10: (15, [1, 6, 7]),
}


def solve():
    covers = {a: [f"object{k}" for k in objects] for a, (_, objects) in ALTERNATIVES.items()}
    cost = {a: c for a, (c, _) in ALTERNATIVES.items()}
    partition_cost, partition = solve_covering(covers, cost, exactly_once=True)
    covering_cost, covering = solve_covering(covers, cost)
    return {
        "partition_cost": partition_cost,
        "partition": partition,
        "covering_cost": covering_cost,
        "covering": covering,
    }


if __name__ == "__main__":
    print(solve())
