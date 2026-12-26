"""Job shop with three jobs and three machines, with and without maintenance (minimal_shop_sat.py).

The second run closes machine 0 from 4 to 8, as in examples/python/jobshop_with_maintenance_sat.py.
"""

import _shop

JOBS = [  # task = (machine, duration)
    [(0, 3), (1, 2), (2, 2)],
    [(0, 2), (2, 1), (1, 4)],
    [(1, 4), (2, 3)],
]


def solve():
    return {
        "objective": _shop.solve(JOBS),
        "objective_with_maintenance": _shop.solve(JOBS, maintenance={0: (4, 8)}),
    }


if __name__ == "__main__":
    print(solve())
