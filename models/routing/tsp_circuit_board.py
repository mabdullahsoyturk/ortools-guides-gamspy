"""Shortest path of a drill over 280 holes of a circuit board (tsp_circuit_board.py).

Distances are Euclidean, rounded down to integers as upstream. Subtour elimination constraints are added iteratively.
"""

import csv
import math
from pathlib import Path

import _tsp

DATA = Path(__file__).resolve().parents[2] / "data" / "circuit_board.csv"


def solve():
    with DATA.open() as file:
        holes = [(int(row["x"]), int(row["y"])) for row in csv.DictReader(file)]
    distance = [[int(math.hypot(x1 - x2, y1 - y2)) for x2, y2 in holes] for x1, y1 in holes]
    return {"objective": _tsp.solve(distance)["objective"]}


if __name__ == "__main__":
    print(solve())
