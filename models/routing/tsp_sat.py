"""Shortest round trip through 40 cities (tsp_sat.py).

Upstream uses one circuit constraint. Here a symmetric edge formulation with subtour cuts, see `_tsp.py`.
"""

import _data
import _tsp


def solve():
    return _tsp.solve(_data.city_distances())


if __name__ == "__main__":
    print(solve())
