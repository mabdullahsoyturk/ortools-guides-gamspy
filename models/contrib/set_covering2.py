"""Put as few telephones as possible on street corners so that every street has one (set_covering2.py)."""

from _d_covering import solve_covering

STREETS = [(1, 2), (2, 3), (4, 5), (7, 8), (6, 7), (2, 6), (1, 6), (4, 7), (2, 4), (5, 8), (3, 5)]


def solve():
    covers = {c: [f"street{s}" for s, ends in enumerate(STREETS) if c in ends] for c in range(1, 9)}
    objective, corners = solve_covering(covers)
    assert all(set(corners) & set(ends) for ends in STREETS)
    return {"objective": objective, "corners": corners}


if __name__ == "__main__":
    print(solve())
