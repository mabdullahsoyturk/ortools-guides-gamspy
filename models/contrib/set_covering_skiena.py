"""Fewest of seven given sets whose union is {1, ..., 12} (set_covering_skiena.py)."""

from _d_covering import solve_covering

SETS = {
    1: [1, 2],
    2: [2, 8],
    3: [5, 6],
    4: [6, 7, 10, 11],
    5: [9, 10],
    6: [1, 2, 3, 5, 9, 10, 11],
    7: [3, 4, 7, 8, 11, 12],
}


def solve():
    objective, chosen = solve_covering({s: [f"e{k}" for k in elements] for s, elements in SETS.items()})
    assert set().union(*(SETS[s] for s in chosen)) == set(range(1, 13))
    return {"objective": objective, "chosen": chosen, "total_elements": sum(len(SETS[s]) for s in chosen)}


if __name__ == "__main__":
    print(solve())
