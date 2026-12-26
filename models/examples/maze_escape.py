"""Walk through all blocks of a 4 x 4 x 4 maze and collect the boxes in order (maze_escape_sat.py).

There are many such paths. The result says whether the path found here meets the conditions.
"""

from itertools import product

import _path

SIZE = 4
BOXES = [(0, 1, 0), (2, 0, 1), (1, 3, 1), (3, 1, 3)]
START, END = (3, 3, 0), (1, 0, 0)


def solve():
    blocks = list(product(range(SIZE), repeat=3))
    number = {block: k for k, block in enumerate(blocks)}
    near = [(number[a], number[b]) for a in blocks for b in blocks if sum(abs(p - q) for p, q in zip(a, b)) == 1]
    order = [(number[a], number[b]) for a, b in zip(BOXES, BOXES[1:])]
    path = _path.solve(len(blocks), near, {number[START]: 0, number[END]: len(blocks) - 1}, order)
    ranks = [path.index(number[box]) for box in BOXES]
    return {"n_blocks": len(set(path)), "boxes_in_order": ranks == sorted(ranks)}


if __name__ == "__main__":
    print(solve())
