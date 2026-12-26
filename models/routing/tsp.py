"""Travelling salesman on a city grid with 17 locations (tsp.py, tsp_distance_matrix.py).

Both samples have the same distances: one computes them from the coordinates, the other lists the matrix.
"""

import _data
import _tsp


def solve():
    return _tsp.solve(_data.DISTANCE)


if __name__ == "__main__":
    print(solve())
