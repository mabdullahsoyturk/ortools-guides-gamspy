"""Smallest committee of senators with a member of every group (set_covering3.py)."""

from _d_covering import solve_covering

GROUPS = {
    "southern": [1, 2, 3, 4, 5],
    "northern": [6, 7, 8, 9, 10],
    "liberals": [2, 3, 8, 9, 10],
    "conservative": [1, 5, 6, 7],
    "democrats": [3, 4, 5, 6, 7, 9],
    "republicans": [1, 2, 8, 10],
}


def solve():
    covers = {s: [group for group, members in GROUPS.items() if s in members] for s in range(1, 11)}
    objective, senators = solve_covering(covers)
    assert all(set(senators) & set(members) for members in GROUPS.values())
    return {"objective": objective, "senators": senators}


if __name__ == "__main__":
    print(solve())
